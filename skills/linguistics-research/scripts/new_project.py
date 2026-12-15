"""Set up a research project or add missing files and merge hook settings in an existing one.

    python3 new_project.py FOLDER --title "Vowel formants in Swabian" --harness claude-code --language r \
        --personal-data yes
    python3 new_project.py FOLDER --update

It creates the folders, AGENTS.md, README.md, decisions.md, data/data-dict.yaml, .gitignore, ai_usage.csv and
tools/, writes the hook settings of each harness named with --harness, starts a git repository and makes the raw
data read-only. --update replaces the scripts in tools/ and the hook settings with those of this version of the
skill. Existing research documents stay as they are.
"""
import argparse
import json
import re
import shutil
from pathlib import Path

from ai_log import write_rows
from common import (CONFIG, DICTIONARY, HOOKS, LOG, MARK, TOOLS, ProjectError, entry, git, git_root,
                    hook_groups, load_config, managed_hook, protect, raw_checks)
from study import PLAN, study_files

SKILL = Path(__file__).resolve().parents[1]
ASSETS = SKILL / "assets"
EXAMPLES = ASSETS / "examples"
SCRIPTS = SKILL / "scripts"
NEXT_SESSION = {
    "claude-code": "Claude Code loads the hooks in its next session.",
    "codex": "Codex runs the hooks once they are trusted: open /hooks (Settings > Hooks in the app) and trust them.",
    "posit-assistant": "Posit Assistant runs project hooks only in a trusted workspace: trust the folder when asked.",
}
CODE = {"r": ["R"], "python": ["src"], "both": ["R", "src"]}
LOCKS = {"r": "`renv.lock`", "python": "`uv.lock`", "both": "`renv.lock` and `uv.lock`"}
FOLDERS = ("analysis", "data/raw", "output", "figures", "paper", "tools")
TEMPLATES = (("AGENTS.md", "AGENTS.md"), ("README.md", "README.md"), ("decisions.md", "decisions.md"),
             ("data-dict.yaml", DICTIONARY.as_posix()), ("gitignore", ".gitignore"))
RAW = "data/raw"


def skill_version():
    """The version in the metadata of SKILL.md, which is the version of the whole skill."""
    found = re.search(r"^\s+version:\s*[\"']?([\w.+-]+)", (SKILL / "SKILL.md").read_text(encoding="utf-8"), re.M)
    if not found:
        raise ProjectError(f"{SKILL / 'SKILL.md'} has no version in its metadata.")
    return found[1]


def rules():
    """The section Rules of SKILL.md, which every project copies into its AGENTS.md."""
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    found = re.search(r"^## Rules\n+(.*?)(?=^## )", text, re.M | re.S)
    if not found:
        raise ProjectError(f"{SKILL / 'SKILL.md'} has no section Rules.")
    return found[1].strip()


def filled(template, values):
    text = (ASSETS / template).read_text(encoding="utf-8")
    if template == DICTIONARY.name:
        values = dict(values, title=json.dumps(values["title"], ensure_ascii=False))
    return re.sub(r"\{\{(\w+)\}\}", lambda match: values[match[1]], text)


def merged_hooks(path, harness):
    """The settings file of a harness with this project's hooks in it, keeping every other setting and hook, or
    None when nothing changes. A file that is not valid JSON stops the setup before anything is written."""
    try:
        current = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    except ValueError as error:
        raise ProjectError(f"{path} is not valid JSON ({error}): fix it and run again. Nothing was changed.")
    if not isinstance(current, dict) or not isinstance(current.get("hooks", {}), dict):
        raise ProjectError(f"{path} does not hold a JSON object with a \"hooks\" object: fix it and run again.")
    wanted = json.loads((ASSETS / "hooks" / f"{harness}.json").read_text(encoding="utf-8"))["hooks"]
    hooks = current.get("hooks", {}).copy()
    result = dict(current, hooks=hooks)
    for event, groups in wanted.items():
        others = []
        for group in hook_groups(hooks, event, path):
            kept = [h for h in group["hooks"] if not managed_hook(h, harness)]
            if kept:
                others.append(dict(group, hooks=kept))
        hooks[event] = others + groups
    return None if result == current else json.dumps(result, indent=2) + "\n"


def tool_copy(name, version):
    """A script for tools/, opened by a line that says where it comes from."""
    source = (SCRIPTS / name).read_text(encoding="utf-8")
    return f"# From linguistics-agents {version}: skills/linguistics-research/scripts/{name}\n{source}"


def start_git(root):
    """Starts a git repository in the folder unless it has one. A folder inside another repository stops the setup,
    since a project needs a repository of its own."""
    top = git_root(root)
    if top is None:
        git(root, "init", "-q")
        return True
    if top != root:
        raise ProjectError(f"{root} is inside the git repository {top}. Run this in {top}, or in a folder outside "
                           "it.")
    return False


def setup(root, title, harnesses, language, personal, update):
    """Creates what is missing and returns the files created, updated and kept, and the notes for the researcher."""
    root.mkdir(parents=True, exist_ok=True)
    root = root.resolve()
    version = skill_version()
    config_path = root / CONFIG
    existed = config_path.exists()
    if existed:
        config = load_config(root)
    else:
        config = {"skill_version": version, "raw": RAW, "personal_data": True, "max_file_mb": 50, "reviewed": []}
    if update:
        for harness, target in HOOKS.items():
            path = root / target
            if path.is_file() and MARK in path.read_text(encoding="utf-8") and harness not in harnesses:
                harnesses.append(harness)
        harnesses = list(dict.fromkeys(harnesses + config.get("harnesses", [])))
        language = config.get("language", language)
    settings = {h: merged_hooks(root / HOOKS[h], h) for h in harnesses}
    created, updated, kept, notes = [], [], [], []
    if start_git(root):
        created.append(".git")
    for folder in FOLDERS + tuple(CODE[language]):
        (root / folder).mkdir(parents=True, exist_ok=True)
    values = {"title": title, "name": re.sub(r"[^a-z0-9]+", "_", root.name.lower()).strip("_") or "project",
              "version": version, "rules": rules(), "code": ", ".join(f"`{c}/`" for c in CODE[language]),
              "lock": LOCKS[language]}
    for template, target in TEMPLATES:
        path = root / target
        if path.exists():
            kept.append(target)
        else:
            path.write_text(filled(template, values), encoding="utf-8")
            created.append(target)
    if (root / LOG).exists():
        kept.append(LOG.as_posix())
    else:
        write_rows(root, [])
        created.append(LOG.as_posix())
    if existed:
        old = config.get("skill_version")
        if update:
            config["skill_version"] = version
        elif old != version:
            notes.append(f"tools/ is from version {old} of the skill, which is now {version}: run again with "
                         "--update to refresh it.")
    if not existed or update or harnesses:
        config["harnesses"] = list(dict.fromkeys(config.get("harnesses", []) + harnesses))
        config.setdefault("language", language)
    if personal is not None:
        config["personal_data"] = personal
    text = json.dumps(config, indent=2) + "\n"
    if existed and config_path.read_text(encoding="utf-8") == text:
        kept.append(CONFIG.as_posix())
    else:
        config_path.write_text(text, encoding="utf-8")
        (updated if existed else created).append(CONFIG.as_posix())
    for name in TOOLS:
        path = root / "tools" / name
        content = tool_copy(name, version)
        if path.exists() and (not update or path.read_text(encoding="utf-8") == content):
            kept.append(f"tools/{name}")
        else:
            (updated if path.exists() else created).append(f"tools/{name}")
            path.write_text(content, encoding="utf-8")
    for harness, text in settings.items():
        target = HOOKS[harness]
        if text is None:
            kept.append(target.as_posix())
        else:
            (updated if (root / target).exists() else created).append(target.as_posix())
            (root / target).parent.mkdir(parents=True, exist_ok=True)
            (root / target).write_text(text, encoding="utf-8")
        notes.append(NEXT_SESSION[harness])
    if not harnesses:
        notes.append("No hook settings were written: run again with --harness and the tools the researcher uses.")
    notes.extend(raw_checks(root, config))
    protect(root / config["raw"])
    return created, updated, kept, notes


def main(argv):
    parser = argparse.ArgumentParser(description="Set up a research project, or add what an existing one lacks.")
    parser.add_argument("folder", nargs="?", default=".", help="the project folder, created if missing")
    parser.add_argument("--example", choices=sorted(p.name for p in EXAMPLES.iterdir() if p.is_dir()),
                        help="copy a simling study into a new folder")
    parser.add_argument("--title", help="the project's title; the folder name when left out")
    parser.add_argument("--harness", action="append", default=[], choices=list(HOOKS),
                        help="a tool that should run the project's hooks; give it once for each tool")
    parser.add_argument("--language", choices=list(CODE), default="r", help="the language of the analysis")
    parser.add_argument("--personal-data", choices=("yes", "no"),
                        help="whether the raw data hold personal data; yes for a new project when left out")
    parser.add_argument("--update", action="store_true", help="replace tools/ and the hook settings")
    args = parser.parse_args(argv)
    root = Path(args.folder).expanduser()
    if args.example:
        parent = next((path for path in root.resolve().parents if path.exists()), root)
        if root.exists() or args.update or git_root(parent):
            raise ProjectError("Choose a new example folder outside any repository, without --update.")
        example = EXAMPLES / args.example
        plan = json.loads((example / PLAN).read_text(encoding="utf-8"))
        root.mkdir(parents=True)
        for name in study_files(plan).union({"LICENSE"}):
            (root / name).parent.mkdir(parents=True, exist_ok=True)
            source = EXAMPLES if name in ("renv.lock", "LICENSE") else example
            shutil.copyfile(source / name, root / name)
        args.language = "python" if "uv.lock" in plan["files"] else "r"
        args.personal_data = "no"
        args.title = (root / "README.md").read_text(encoding="utf-8").splitlines()[0][2:]
    title = args.title or root.resolve().name.replace("_", " ").replace("-", " ").capitalize()
    personal = None if args.personal_data is None else args.personal_data == "yes"
    harnesses = list(dict.fromkeys(args.harness))
    created, updated, kept, notes = setup(root, title, harnesses, args.language, personal, args.update)
    print(f"Project: {root.resolve()}")
    print("Created: " + (", ".join(created) or "nothing"))
    print("Updated: " + (", ".join(updated) or "nothing"))
    print("Kept as they were: " + (", ".join(kept) or "nothing"))
    for note in notes:
        print(f"- {note}")
    return 0


if __name__ == "__main__":
    entry(main)
