"""Project scripts share these functions for paths, settings, Git and JSON Lines files.

new_project.py copies this file and the scripts that use it into a project's tools/ folder, so every path here is
taken relative to the project that holds that folder.
"""
import csv
import json
import math
import os
import shutil
import stat
import subprocess
import sys
from datetime import date
from pathlib import Path, PurePosixPath

TOOLS = ("common.py", "ai_log.py", "check_project.py", "hook.py", "dependencies.py", "dictionary.py", "study.py",
         "workflow.py", "anonymous.py", "references.py", "evidence.py")
TOOL_PATHS = tuple("tools/" + name for name in TOOLS)
HOOKS = {
    "claude-code": Path(".claude") / "settings.json",
    "codex": Path(".codex") / "hooks.json",
    "posit-assistant": Path(".posit") / "assistant" / "settings.json",
}
MARK = "tools/hook.py"
ROOT = Path(__file__).resolve().parents[1]
CONFIG = Path("tools") / "config.json"
LOG = Path("ai_usage.csv")
DICTIONARY = PurePosixPath("data/data-dict.yaml")
DECISIONS = Path("decisions.md")
WRITABLE = stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH


def today():
    """The date on this computer, which is the date the researcher sees."""
    return date.today().isoformat()


def from_json(text, name, advice):
    """The value of a JSON text, or a ProjectError that names the file and says what to do when it is not JSON."""
    def distinct_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ProjectError(f"Repeated key in {Path(name).name}: {key}")
            result[key] = value
        return result

    try:
        return json.loads(text, object_pairs_hook=distinct_keys)
    except ValueError as error:
        raise ProjectError(f"{name} is not valid JSON ({error}){advice}")


def check_regular(path):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise ProjectError(f"Use a regular file without links: {path.name}")
    return info.st_mode


def local(name, root=ROOT):
    if not isinstance(name, str) or not name or "\x00" in name or "\\" in name or ":" in name:
        raise ProjectError("Use relative file names with forward slashes.")
    path = root / name
    if (Path(name).is_absolute() or path.relative_to(root).as_posix() != name or
            ".." in path.parts or ".git" in name.casefold().split("/") or path.resolve() != path or path == root):
        raise ProjectError(f"Use a regular project file without links: {name}")
    if path.exists() and not path.is_dir():
        check_regular(path)
    return path


def load_config(root):
    """The project's settings from tools/config.json, or a ProjectError naming the file when it is missing or
    broken."""
    path = local(CONFIG.as_posix(), root)
    try:
        text = path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise ProjectError(f"{path} is missing: run new_project.py of the linguistics-agents skill again.")
    config = from_json(text, path, ": fix it or run new_project.py again.")
    if not isinstance(config, dict) or not isinstance(config.get("raw"), str):
        raise ProjectError(f"{path} has no \"raw\" folder: run new_project.py again.")
    raw = config["raw"].rstrip("/")
    reserved = {".git", CONFIG.parts[0], *(target.parts[0] for target in HOOKS.values())}
    if raw.split("/")[0].casefold() in reserved or raw.casefold() == str(DICTIONARY.parent):
        raise ProjectError(f"Choose a raw folder separate from project settings and derived data in {path}.")
    folder = local(raw, root)
    if folder.exists() and not folder.is_dir():
        raise ProjectError(f"Choose a raw folder in {path}.")
    config["raw"] = raw
    if (not isinstance(config.get("harnesses", []), list)
            or any(not isinstance(h, str) or h not in HOOKS for h in config.get("harnesses", []))
            or config.get("language", "r") not in ("r", "python", "both")):
        raise ProjectError(f"Check harnesses and language in {path}.")
    if not isinstance(config.get("personal_data", True), bool):
        raise ProjectError(f"Set personal_data to true or false in {path}.")
    reviewed = config.get("reviewed", [])
    if not isinstance(reviewed, list) or not all(isinstance(item, str) and item.strip() for item in reviewed):
        raise ProjectError(f"Use a list of file patterns for reviewed in {path}.")
    limit = config.get("max_file_mb", 50)
    if type(limit) not in (int, float) or limit <= 0 or (isinstance(limit, float) and not math.isfinite(limit)):
        raise ProjectError(f"Set max_file_mb to a positive number in {path}.")
    return config


def managed_hook(handler, harness):
    command = field(handler, "command")
    return MARK in command and harness in command


def hook_groups(settings, event, path):
    groups = settings.get(event, [])
    if isinstance(groups, list):
        for group in groups:
            handlers = group.get("hooks") if isinstance(group, dict) else None
            if not isinstance(handlers, list) or not all(isinstance(h, dict) for h in handlers):
                break
        else:
            return groups
    raise ProjectError(f"Check the {event} hook groups in {path}.")


def field(event, key):
    """A text value of a JSON object, such as a hook event or a CSL record, or an empty string when it has none."""
    value = event.get(key)
    return value if isinstance(value, str) else ""


def entry(main):
    """Runs the main function of a script and ends with its exit code. Problems the researcher can fix, and git
    failures, end the script with their message and no traceback."""
    try:
        sys.exit(main(sys.argv[1:]))
    except (ProjectError, OSError, UnicodeError) as error:
        sys.exit(str(error))
    except subprocess.CalledProcessError as error:
        sys.exit(f"git failed: {(error.stderr or '').strip() or error}")


def has_git(root):
    """Whether the project folder holds its own Git repository. An archive extracted for review has none."""
    return (root / ".git").exists()


def git(folder, *args):
    """The output of a git command run in a folder. A failing command raises subprocess.CalledProcessError, and a
    computer without git a ProjectError."""
    if shutil.which("git") is None:
        raise ProjectError("git is not installed: install it as setup.md of the linguistics-agents skill says.")
    done = subprocess.run(["git", *args], cwd=folder, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", check=True, env=dict(os.environ, LC_ALL="C"))
    return done.stdout


def git_root(folder):
    """The top folder of the git repository that holds a folder, or None when it is in none."""
    try:
        return Path(git(folder, "rev-parse", "--show-toplevel").strip()).resolve()
    except subprocess.CalledProcessError as error:
        if error.stderr.startswith("fatal: not a git repository ("):
            return None
        raise


def records(path, required, exact=False):
    """Read CSV rows without printing their contents. Logs must also be safe to write back."""
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, strict=True)
        try:
            names = rows.fieldnames or []
            missing = set(required) - set(names)
            if missing:
                raise ProjectError(f"{path.name} lacks the columns {', '.join(sorted(missing))}. Restore the header.")
            if len(set(names)) != len(names) or (exact and len(names) != len(required)):
                raise ProjectError(f"{path.name} has extra or repeated columns.")
            for row in rows:
                if None in row or None in row.values():
                    raise ProjectError(f"Check the columns in {path.name} at line {rows.line_num}.")
                yield row
        except csv.Error as error:
            raise ProjectError(f"Cannot read {path.name} near line {rows.line_num}: {error}")


def objects(path):
    """Keep valid events and report unreadable ones without displaying transcript content."""
    if not path.is_file():
        return
    with path.open(encoding="utf-8") as lines:
        for index, line in enumerate(lines, 1):
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                print(f"Invalid transcript JSON at line {index}. Session details may be incomplete.", file=sys.stderr)
                continue
            if isinstance(event, dict):
                yield event
            else:
                print(f"Expected a transcript object at line {index}. Check the session log.", file=sys.stderr)


def inside(path, folder):
    """Whether a path is the folder or lies within it."""
    path, folder = Path(os.path.abspath(path)), Path(os.path.abspath(folder))
    return path == folder or folder in path.parents


def raw_checks(root, config):
    raw = config["raw"].rstrip("/") + "/"
    issues = []
    if subprocess.run(["git", "check-ignore", "--no-index", "-q", raw], cwd=root).returncode:
        issues.append(f"{raw} is not ignored. Add /{raw} to .gitignore before adding data.")
    if git(root, "ls-files", "--", raw):
        issues.append(f"{raw} already contains tracked files. Review them before sharing.")
    return issues


def protect(folder):
    """Check all raw files before making any of them read-only. Leave symbolic links alone."""
    if not folder.exists():
        return

    def stop(error):
        raise error

    changes = []
    for top, _, names in os.walk(folder, onerror=stop):
        for name in names:
            path = Path(top) / name
            if path.is_symlink():
                continue
            mode = check_regular(path)
            if mode & WRITABLE:
                changes.append(path)
    for path in changes:
        path.chmod(check_regular(path) & ~WRITABLE)


class ProjectError(Exception):
    """A problem with the project's own files that the researcher has to fix, with a message saying how."""
