"""The hooks of a research project for Claude Code, Codex and Posit Assistant. Each tool runs this script with its
own name and passes the event as JSON on standard input:

    python3 tools/hook.py claude-code | codex | posit-assistant

- When a session starts, it adds the session to ai_usage.csv, makes the raw data read-only and tells the agent the
  project's rules.
- Before a tool call, it stops changes to raw data and to tools/, reading raw data that hold personal data, git
  commands that discard or rewrite work, and commits in which check_project.py finds problems. A stopped call exits
  with code 2 and gives the reason on standard error, which all three tools pass to the agent.
- When the agent stops, it adds the tool version and the models to the log and, if the purpose of the session is
  still missing, asks the agent once to record it.

The hooks catch common mistakes. A command can still reach raw data in ways no pattern foresees.
"""
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

import ai_log
import check_project
from common import (CONFIG, DECISIONS, LOG, ROOT, ProjectError, check_regular, entry, field, git, git_root,
                    inside, load_config, protect)

SHELL = {"Bash", "bash", "shell", "exec_command"}
READING = {"Read", "read", "Grep", "Glob", "grep", "glob"}
WRITING = {"Edit", "Write", "MultiEdit", "NotebookEdit", "edit", "write", "apply_patch"}
PATH_KEYS = ("file_path", "path", "filePath", "notebook_path")
PATCH = re.compile(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", re.M)
OPERATORS = set(";|&()\n")
WRAPPERS = {"sudo", "env", "command", "time", "nohup", "exec", "xargs"}
ASSIGNMENT = re.compile(r"^[A-Za-z_]\w*=")
CHANGING = {"rm", "rmdir", "mv", "unlink", "shred", "truncate", "chmod", "chown", "dd"}
CHANGING_GIT = {"rm", "mv", "checkout", "restore", "clean", "reset", "stash"}
IN_PLACE = {"sed", "perl"}
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}
DISCARDS = ("This git command can discard or rewrite work ({}). Explain to the researcher what it would do. If they "
            "want it, they run it themselves.")
SHELLS = {"bash", "sh", "zsh"}
TOOLS = ROOT / CONFIG.parent
PERSONAL = ("The raw data in {}/ hold personal data, so the agent does not open, list or print them. Write the code "
            "that reads them into a script or Quarto document in the project, run it, and print only results without "
            "personal data.")
UNCHANGED = ("The raw data in {}/ are never changed, moved or deleted. Write derived data to data/ instead. If a raw "
             "file itself is wrong, tell the researcher.")
TOOLS_UNCHANGED = ("tools/ holds the checks and settings of the project, and the agent does not change them. Tell the "
                   "researcher what should change and why: they edit tools/config.json themselves, and "
                   "new_project.py --update refreshes the scripts.")


def commit_input(command):
    """Skip only a quoted document sent directly to git commit, up to its first terminator."""
    header, _, body = command.partition("\n")
    match = re.fullmatch(r"""\s*((?:[\w./ *-]+&&\s*)*git\s+commit(?:\s+-q)?\s+-F\s+-)"""
                         r"""\s*<<\s*(['"])(\w+)\2\s*""", header)
    if match:
        end = re.search(rf"^{match[3]}$", body, re.M)
        if end:
            return match[1] + body[end.end():]
    return command


def words(command):
    """Split simple commands, keeping Windows path separators and rejecting incomplete quotes."""
    lexer = shlex.shlex(commit_input(command), posix=True, punctuation_chars="();<>|&\n")
    if os.name == "nt":
        lexer.escape = ""
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    tokens = list(lexer)
    current = []
    for token in tokens:
        if token and set(token) <= OPERATORS:
            if current:
                yield current
            current = []
        else:
            current.append(token)
    if current:
        yield current


def program(command):
    """The program a simple command runs, without variable settings and wrappers such as sudo, and its
    arguments."""
    for index, word in enumerate(command):
        name = Path(word).name
        if not ASSIGNMENT.match(word) and name not in WRAPPERS:
            return name, command[index + 1:]
    return "", []


def git_call(args):
    """The subcommand of a git call, its arguments and the folder given with -C."""
    folder, i = None, 0
    while i < len(args) and args[i].startswith("-"):
        if args[i] in GIT_OPTIONS_WITH_VALUE:
            folder = args[i + 1] if args[i] == "-C" and i + 1 < len(args) else folder
            i += 2
        else:
            i += 1
    return (args[i], args[i + 1:], folder) if i < len(args) else ("", [], folder)


def short_flags(args):
    return "".join(a[1:] for a in args if a.startswith("-") and not a.startswith("--"))


def discarding(sub, args):
    """What makes a git subcommand discard or rewrite work, or an empty string when it does neither."""
    flags, short = set(args), short_flags(args)
    if sub == "push" and (any(a.startswith(("--force", "+", ":")) for a in args) or flags & {"--mirror", "--delete"}
                          or set(short) & set("fd")):
        return "a forced push or a deleted branch on the remote"
    if sub == "reset" and "--hard" in flags:
        return "reset --hard throws away uncommitted changes"
    if sub == "clean" and ("--force" in flags or "f" in short):
        return "clean deletes untracked files"
    if sub == "checkout" and (flags & {"--", ".", "--force"} or "f" in short):
        return "checkout over files throws away their changes"
    if sub == "restore" and not (flags & {"--staged", "-S"} and not flags & {"--worktree", "-W"}):
        return "restore throws away changes to files"
    if sub == "branch" and ("D" in short or {"--delete", "--force"} <= flags):
        return "a branch deleted with its unmerged commits"
    if sub in ("rebase", "filter-branch", "filter-repo"):
        return f"{sub} rewrites history"
    if sub == "commit" and "--amend" in flags:
        return "commit --amend rewrites the last commit"
    if sub == "stash" and args[:1] in (["drop"], ["clear"]):
        return "stash drop and clear delete stashed changes"
    return ""


def shell_command(given):
    """The command line of a shell tool call: a string, or a list of words such as ["bash", "-lc", "..."]."""
    if isinstance(given, list) and all(isinstance(w, str) for w in given):
        if len(given) == 3 and Path(given[0]).name in SHELLS and given[1] in ("-c", "-lc"):
            return given[2]
        return shlex.join(given)
    return given if isinstance(given, str) else ""


def protected_path(path, folder):
    return inside(path, folder) or inside(path.resolve(), folder)


def mentions(word, cwd, folder, named):
    """Whether a word of a command names a folder of the project, such as the raw data, or something in it."""
    value = word.split("=", 1)[1] if word.startswith("-") and "=" in word else word
    return named in value or protected_path(Path(cwd) / os.path.expanduser(value), folder)


def targets(simple, name, args, sub):
    """The words of a simple command that name what it changes: the arguments of a program that deletes, moves or
    changes files in place, and the files its output is written to."""
    found = [simple[i + 1] for i, word in enumerate(simple[:-1]) if word in (">", ">>")]
    if name in CHANGING or sub in CHANGING_GIT or (name in IN_PLACE and any(a.startswith("-i") for a in args)):
        found += args
    return found


def protected_change(matches, raw, named):
    if matches(raw, named):
        return UNCHANGED.format(named)
    if matches(TOOLS, CONFIG.parent.as_posix() + "/"):
        return TOOLS_UNCHANGED
    return ""


def literal_messages(args):
    """Accept only message options and flags that cannot consume another argument."""
    values = iter(args)
    for arg in values:
        if arg in ("-m", "--message"):
            if next(values, None) is None:
                return False
        elif arg not in ("-q", "--quiet", "-a", "--all") and not arg.startswith(("-m", "--message=")):
            return False
    return True


def raw_operation(simple, here, raw):
    """Allow explicit checksum inputs and a single import with overwrite protection."""
    if simple[0] in ("python", "python3") and simple[1:4] == ["tools/workflow.py", "check", "--fingerprint"]:
        inputs = simple[4:]
        if inputs[-3:] == ["2", ">&", "1"]:
            inputs = inputs[:-3]
        return (here.resolve() == ROOT and bool(inputs) and
                all(re.fullmatch(r"[\w./ -]+", path) and not path.startswith("-") and
                    inside((here / path).resolve(), raw) for path in inputs))
    if len(simple) != 4 or simple[:2] != ["mv", "-n"] or simple[2].startswith("-"):
        return False
    source, target = (here / os.path.expanduser(arg) for arg in simple[2:])
    if target.is_dir():
        target /= source.name
    if not inside(target.parent.resolve(), raw) or protected_path(source, raw) or protected_path(source, TOOLS):
        return False
    check_regular(source)
    return not os.path.lexists(target)


def shell_refusal(command, cwd, raw, named, personal):
    """Why a shell command may not run because of the raw data or tools/, or an empty string. A `cd` moves the
    folder that later paths in the line are read from."""
    here = Path(cwd)
    literal = not re.search(r"[`$*?\[{}#]", command)
    try:
        commands = [(simple, *program(simple)) for simple in words(command)]
    except ValueError as error:
        return f"Check the command quoting before running it ({error})."
    for index, (simple, name, args) in enumerate(commands):
        sub, rest, folder = git_call(args) if name == "git" else ("", [], None)
        if sub:
            reason = discarding(sub, rest)
            if reason:
                return DISCARDS.format(reason)
        if index == 0 and literal and raw_operation(simple, here, raw):
            continue
        message = (literal and simple[:2] == ["git", "commit"] and literal_messages(rest)
                   and not any(word in ("<", ">", ">>", "<<", "<>") for word in rest))
        if personal and not message and any(mentions(w, here, raw, named) for w in simple):
            return PERSONAL.format(named)
        changed = targets(simple, name, args, sub)
        if changed:
            reason = protected_change(lambda folder, label: any(mentions(w, here, folder, label) for w in changed),
                                      raw, named)
            if reason:
                return reason
        if name == "cd" and args:
            here = here / os.path.expanduser(args[-1])
        if sub == "commit" and git_root(here / (folder or ".")) == ROOT:
            if any(previous != "cd" for _, previous, _ in commands[:index]):
                return "Run the commit as a separate command so the checks see the final staged files."
            scope = "commit_all" if "--all" in rest or "a" in short_flags(rest) else "staged"
            found = check_project.problems(ROOT, scope)
            if found:
                return ("The commit was stopped by tools/check_project.py. Review these issues with the researcher "
                        "before committing again.\n" + "\n".join(f"- {p}" for p in found))
    return ""


def tool_paths(given, cwd):
    """The files a file tool reads or changes: named in its input, or in the file headers of a patch."""
    found = []
    for key in PATH_KEYS:
        if isinstance(given.get(key), str):
            found.append(given[key])
    for value in given.values():
        if isinstance(value, str):
            found += [match.strip() for match in PATCH.findall(value)]
    return [Path(cwd) / os.path.expanduser(path) for path in found]


def refused(event, config):
    """Why a tool call may not run, or an empty string when it may."""
    tool, given = event.get("tool_name"), event.get("tool_input")
    given = given if isinstance(given, dict) else {}
    cwd = field(event, "cwd") or os.getcwd()
    raw, named, personal = ROOT / config["raw"], config["raw"], config.get("personal_data", True)
    if tool in SHELL:
        command = shell_command(given.get("command", given.get("cmd")))
        return shell_refusal(command, cwd, raw, named, personal)
    paths = tool_paths(given, cwd)
    if tool in WRITING:
        return protected_change(lambda folder, _: any(protected_path(p, folder) for p in paths), raw, named)
    if tool in READING and personal and any(protected_path(p, raw) for p in paths):
        return PERSONAL.format(named)
    return ""


def context(config, session):
    """What the agent is told when a session starts."""
    personal = (" and hold personal data: do not open, list or print them. Write code that reads them and prints "
                "only results without personal data" if config.get("personal_data", True) else "")
    return "\n".join([
        f"This research project was set up with the linguistics-research skill {config.get('skill_version', '')}. "
        "Read AGENTS.md before you start, and use the skill if it is installed.",
        f"- This session is {session or 'without an id'} in {LOG}. Before you report work as done, record what it "
        f"was for: python3 tools/ai_log.py purpose \"...\" --session {session}",
        f"- The raw data in {config['raw']}/ are read-only{personal}.",
        f"- Analytic decisions belong to the researcher: propose them, and record the agreed ones in {DECISIONS}.",
        "- Commit only when the researcher agrees. tools/check_project.py runs before each commit.",
    ])


def start(harness, event, config):
    session = field(event, "session_id")
    ai_log.record(ROOT, session, models=[field(event, "model")], tool=ai_log.TOOLS[harness],
                  skill_version=config.get("skill_version", ""))
    protect(ROOT / config["raw"])
    print(context(config, session))


def stop(harness, event):
    session = field(event, "session_id")
    version, models = ai_log.details(harness, event)
    row = ai_log.record(ROOT, session, models=models, tool=ai_log.TOOLS[harness], tool_version=version)
    changed = git(ROOT, "status", "--porcelain", "--", ".", f":(exclude){LOG.as_posix()}").strip()
    if row["purpose"] or event.get("stop_hook_active") or not changed:
        return
    print(json.dumps({"decision": "block", "reason": (
        f"Record what this session was for in {LOG}, in a few words (such as data cleaning, plotting code, model "
        f"fitting): python3 tools/ai_log.py purpose \"...\" --session {session}. Then finish your answer.")}))


def main(argv):
    if len(argv) != 1 or argv[0] not in ai_log.TOOLS:
        print(f"Usage: python3 tools/hook.py {' | '.join(ai_log.TOOLS)}", file=sys.stderr)
        return 1
    try:
        event = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    except ValueError:
        print("tools/hook.py: the hook input is not JSON.", file=sys.stderr)
        return 1
    if not isinstance(event, dict):
        print("tools/hook.py: the hook input is not a JSON object.", file=sys.stderr)
        return 1
    config = load_config(ROOT)
    name = event.get("hook_event_name")
    if name == "SessionStart":
        start(argv[0], event, config)
    elif name == "PreToolUse":
        try:
            reason = refused(event, config)
        except (ProjectError, OSError, UnicodeError, subprocess.CalledProcessError, RuntimeError) as error:
            reason = f"Project check failed. Review before retrying. {error}"
        if reason:
            print(reason, file=sys.stderr)
            return 2
    elif name == "Stop":
        stop(argv[0], event)
    return 0


if __name__ == "__main__":
    entry(main)
