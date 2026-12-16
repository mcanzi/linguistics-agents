"""Log each agent session in one row of ai_usage.csv. Record the date, tool and version, models,
version of the linguistics-research skill, session ID and purpose.

hook.py fills in most of each row. Run these commands from the project folder.

    python3 tools/ai_log.py purpose "cleaned the formant data" --session ID
    python3 tools/ai_log.py add --tool "Claude.ai" --model "Claude Opus 5.5" --purpose "wrote the plotting code"
    python3 tools/ai_log.py disclosure
"""
import argparse
import csv
import json
import re
import sys
import tempfile
from pathlib import Path

from common import LOG, ROOT, WRITABLE, ProjectError, entry, field, load_config, local, objects, records, today

FIELDS = ("date", "tool", "tool_version", "model", "skill_version", "session", "purpose")
TOOLS = {"claude-code": "Claude Code", "codex": "Codex", "posit-assistant": "Posit Assistant"}
SEPARATOR = "; "
NOT_RECORDED = "not recorded"
SESSION = re.compile(r"[\w.-]+")


def log_path(root):
    return local(LOG.as_posix(), root)


def read_rows(root):
    """The rows of ai_usage.csv, or none when the file does not exist yet."""
    path = log_path(root)
    if not path.is_file():
        return []
    return list(records(path, FIELDS, exact=True))


def write_rows(root, rows):
    path = log_path(root)
    if path.exists() and not path.stat().st_mode & WRITABLE:
        raise ProjectError(f"{LOG} is read-only. Check its permissions before logging.")
    with tempfile.TemporaryDirectory(dir=root) as folder:
        pending = Path(folder) / LOG
        with pending.open("x", encoding="utf-8", newline="") as table:
            writer = csv.DictWriter(table, fieldnames=FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        if path.exists():
            pending.chmod(path.stat().st_mode & 0o777)
        pending.replace(path)


def merged(old, new):
    """Two lists of models as one, each model once, in the order they were first seen."""
    names = [name for name in old.split(SEPARATOR) + list(new) if name]
    return SEPARATOR.join(dict.fromkeys(names))


def record(root, session, models=(), **fields):
    """Adds the row of a session or updates it. Models are added to those already recorded, and empty values
    never replace recorded ones."""
    rows = read_rows(root)
    row = next((r for r in rows if session and r["session"] == session), None)
    if row is None:
        row = dict.fromkeys(FIELDS, "")
        row.update(date=today(), session=session)
        rows.append(row)
    row.update({key: value for key, value in fields.items() if value})
    row["model"] = merged(row["model"], models)
    write_rows(root, rows)
    return row


def transcript(event, subagents=False):
    given = field(event, "transcript_path")
    if given:
        path = Path(given).expanduser()
        yield from objects(path)
        if subagents:
            for file in sorted(path.with_suffix("").glob("subagents/*.jsonl")):
                yield from objects(file)


def claude_code(event, models):
    """Read the Claude Code transcript and any subagent transcripts."""
    version = ""
    for line in transcript(event, subagents=True):
        version = field(line, "version") or version
        message = line.get("message")
        model = field(message, "model") if isinstance(message, dict) else ""
        if model and model != "<synthetic>":
            models.append(model)
    return version


def codex(event, models):
    """Read Codex version and model records from the rollout."""
    version = ""
    for line in transcript(event):
        payload = line.get("payload")
        if not isinstance(payload, dict):
            continue
        if line.get("type") == "session_meta":
            version = field(payload, "cli_version") or version
        elif line.get("type") == "turn_context":
            models.append(field(payload, "model"))
    return version


def posit_assistant(event, models):
    """Read models from the session and the version from the local Positron extension list when available."""
    session = field(event, "session_id")
    home = Path.home()
    if SESSION.fullmatch(session):
        folder = next((home / ".posit" / "assistant" / "workspaces").glob(f"*/{session}"), None)
        for line in objects(folder / "lm-messages.jsonl") if folder else ():
            message = line.get("message") if isinstance(line.get("message"), dict) else {}
            if message.get("role") != "assistant":
                continue
            options = message.get("providerOptions")
            metadata = options.get("providerMetadata") if isinstance(options, dict) else None
            if isinstance(metadata, dict):
                models.extend(field(m, "modelId") for m in metadata.values() if isinstance(m, dict))
    extensions = home / ".positron" / "extensions" / "extensions.json"
    if not extensions.is_file():
        return ""
    try:
        installed = json.loads(extensions.read_text(encoding="utf-8"))
    except ValueError as error:
        print(f"Cannot read extensions.json ({error}). Verify the Posit Assistant version.", file=sys.stderr)
        return ""
    if not isinstance(installed, list):
        print("Expected a list in extensions.json. Verify the Posit Assistant version.", file=sys.stderr)
        return ""
    for extension in installed:
        identifier = extension.get("identifier") if isinstance(extension, dict) else None
        if isinstance(identifier, dict) and identifier.get("id") == "posit.assistant":
            return field(extension, "version")
    return ""


READERS = {"claude-code": claude_code, "codex": codex, "posit-assistant": posit_assistant}


def details(harness, event):
    """The tool version and models of the session a hook event belongs to, as far as the tool records them."""
    models = [field(event, "model")]
    version = READERS[harness](event, models)
    return version, models


def unexplained(rows):
    """The sessions whose purpose has not been recorded."""
    return [row["session"] or row["date"] for row in rows if not row["purpose"].strip()]


def disclosure(rows):
    """One sentence for each tool, version and models in the log, for the statement on AI use in a paper."""
    groups = {}
    for row in rows:
        key = (row["tool"] or "An unnamed tool", row["tool_version"], row["model"])
        groups.setdefault(key, []).append(row)
    sentences = []
    for (tool, version, model), group in groups.items():
        days = sorted({row["date"] for row in group})
        span = days[0] if len(days) == 1 else f"{len(days)} days between {days[0]} and {days[-1]}"
        purposes = [p for p in dict.fromkeys(row["purpose"] for row in group) if p and p != NOT_RECORDED]
        named = f"{tool} {version}".strip() + (f" with {model.replace(SEPARATOR, ' and ')}" if model else "")
        sentences.append(f"{named}, on {span}" + (f", for {'; '.join(purposes)}." if purposes else "."))
    return sentences


def main(argv):
    parser = argparse.ArgumentParser(description="Keep the project's log of AI use, ai_usage.csv.")
    commands = parser.add_subparsers(dest="command", required=True)
    purpose = commands.add_parser("purpose", help="record what a session was for")
    purpose.add_argument("purpose", metavar="text")
    purpose.add_argument("--session", help="session ID (defaults to the latest session)")
    added = commands.add_parser("add", help="add a row for a session that no hook logged, such as a chat")
    added.add_argument("--tool", required=True)
    added.add_argument("--model", required=True)
    added.add_argument("--purpose", required=True)
    added.add_argument("--tool-version", default="")
    added.add_argument("--date", default="")
    commands.add_parser("disclosure", help="print the tools, versions, models, dates and purposes in the log")
    args = parser.parse_args(argv)
    if args.command != "disclosure" and not args.purpose.strip():
        parser.error("Describe the session purpose in a few words.")
    rows = read_rows(ROOT)
    if args.command == "purpose":
        row = next((r for r in reversed(rows) if r["session"] == args.session), None) if args.session else \
            (rows[-1] if rows else None)
        if row is None:
            raise ProjectError(f"No session {args.session or ''} in {LOG}: check the id the session started with.")
        row["purpose"] = args.purpose
        write_rows(ROOT, rows)
    elif args.command == "add":
        rows.append({**dict.fromkeys(FIELDS, ""), "date": args.date or today(), "tool": args.tool,
                     "tool_version": args.tool_version, "model": args.model,
                     "skill_version": load_config(ROOT).get("skill_version", ""), "purpose": args.purpose})
        write_rows(ROOT, rows)
    else:
        print("\n".join(disclosure(rows)) or f"{LOG} has no sessions yet.")


if __name__ == "__main__":
    entry(main)
