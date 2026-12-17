"""Check for raw data, large files, possible personal data and undocumented data files before a commit.
Also check the R or Python lockfile and the log of AI use.

hook.py runs it when an agent commits. Run either command in the project folder.
The first checks staged files. The second checks every file in the project.

    python3 tools/check_project.py
    python3 tools/check_project.py --all
"""
import argparse
import fnmatch
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from ai_log import read_rows, unexplained
from common import CONFIG, DICTIONARY, LOG, ROOT, ProjectError, entry, git, inside, load_config, local, raw_checks
from dependencies import DOCUMENTS, LOCKS, dependencies
from dictionary import HEADER_LIMIT, TABLES, compare, header, tables

PERSONAL = {
    "name", "first_name", "firstname", "last_name", "lastname", "surname", "family_name", "full_name",
    "participant_name", "speaker_name", "email", "e_mail", "email_address", "phone", "phone_number", "telephone",
    "mobile", "address", "street", "postcode", "zip", "zip_code", "ip", "ip_address", "prolific_id", "prolific_pid",
    "worker_id", "workerid", "mturk_id", "date_of_birth", "birth_date", "birthdate", "birthday", "dob",
}
RECORDINGS = {".wav", ".mp3", ".flac", ".m4a", ".aac", ".ogg", ".aif", ".aiff", ".mp4", ".mov", ".avi", ".mkv",
              ".webm"}
BINARY_TABLES = {".parquet", ".feather", ".arrow", ".rds", ".rda", ".rdata", ".xlsx", ".xls", ".xlsm", ".xlsb",
                 ".ods", ".sav", ".dta"}
DATA = {*TABLES, *BINARY_TABLES}
MEGABYTE = 1024 * 1024
WORD = re.compile(r"[^a-z0-9]+")


def listed(output):
    return [name for name in output.split("\0") if name]


def files(root, scope):
    """The files to check: those staged for the next commit ("staged"), those plus the tracked files a
    `git commit -a` would add ("commit_all"), or every file in the project that git does not ignore ("all")."""
    if scope == "all":
        return listed(git(root, "ls-files", "-co", "--exclude-standard", "-z"))
    names = listed(git(root, "diff", "--cached", "--name-only", "-z", "--diff-filter=ACDMR"))
    if scope == "commit_all":
        names += listed(git(root, "diff", "--name-only", "-z", "--diff-filter=ACDMR"))
    return names


def reviewed(name, config):
    return any(fnmatch.fnmatch(name, pattern) for pattern in config.get("reviewed", []))


def suffix(name):
    return "." + name.rsplit(".", 1)[-1].lower() if "." in name.rsplit("/", 1)[-1] else ""


def validated(root):
    """What the data-dict validator says about data-dict.yaml, when the validator is installed."""
    program = shutil.which("data-dict")
    if not program or not (root / DICTIONARY).is_file():
        return []
    try:
        done = subprocess.run([program, "validate-spec", str(DICTIONARY)], cwd=root, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=60)
    except subprocess.TimeoutExpired:
        return [f"data-dict validate-spec {DICTIONARY} took longer than a minute: run it by hand."]
    if done.returncode == 0:
        return []
    said = (done.stdout + done.stderr).strip().splitlines()
    return [f"{DICTIONARY} does not follow the data-dict format:\n  " + "\n  ".join(said[:20])]


def read_index(root, snapshot, names):
    """Read Git blobs directly so checkout filters and working edits cannot change the contents."""
    with tempfile.TemporaryFile() as requests:
        for name in names:
            requests.write(f":{name}\n".encode())
        requests.seek(0)
        with subprocess.Popen(["git", "cat-file", "--batch"], cwd=root, stdin=requests,
                              stdout=subprocess.PIPE) as process:
            response = process.stdout
            for name in names:
                fields = response.readline().split()
                if len(fields) != 3 or fields[1] != b"blob":
                    raise ProjectError(f"Cannot read staged file {name}.")
                path = snapshot / name
                path.parent.mkdir(parents=True, exist_ok=True)
                remaining = int(fields[2])
                keep = 4 * (HEADER_LIMIT + 1) if name != LOG.as_posix() and suffix(name) in TABLES else remaining
                with path.open("wb") as target:
                    while remaining:
                        data = response.read(min(remaining, MEGABYTE))
                        if not data:
                            raise ProjectError(f"Incomplete staged file {name}.")
                        if keep:
                            target.write(data[:keep])
                            keep = max(0, keep - len(data))
                        remaining -= len(data)
                response.read(1)
            if process.wait():
                raise ProjectError("Git could not read the staged files.")


def problems(root, scope="staged", declared=()):
    config = load_config(root)
    if scope == "all":
        names = [name for name in sorted(set(files(root, scope)).union(declared)) if local(name, root).is_file()]
        return raw_checks(root, config) + inspect_files(root, config, names, names, {})
    changed = set(files(root, scope))
    tracked = set()
    for item in listed(git(root, "ls-files", "--stage", "-z")):
        mode, _, name = item.partition("\t")
        if name in changed and mode.startswith("120000 "):
            raise ProjectError(f"Review the staged symbolic link before committing: {name}")
        tracked.add(name)
    if scope == "commit_all":
        tracked = {name for name in tracked if local(name, root).is_file()}
    if DICTIONARY.as_posix() in changed:
        changed.update(name for name in tracked if name.startswith("data/") and suffix(name) in DATA)
    names = sorted(changed & tracked)
    if scope == "commit_all":
        return inspect_files(root, config, tracked, names, {})
    if any("\n" in name for name in tracked):
        raise ProjectError("Rename files containing line breaks before committing.")
    with tempfile.TemporaryDirectory() as folder:
        snapshot = Path(folder).resolve()
        sizes = {}
        if names:
            query = "".join(f":{name}\n" for name in names)
            result = subprocess.run(["git", "cat-file", "--batch-check=%(objectsize)"], cwd=root,
                                    input=query.encode(), capture_output=True, check=True)
            sizes = dict(zip(names, map(int, result.stdout.splitlines())))
        needed = {DICTIONARY.as_posix(), LOG.as_posix(), CONFIG.as_posix(), *LOCKS}
        for name in tracked:
            if inside(root / name, root / config["raw"]):
                continue
            if suffix(name) in DOCUMENTS or (name in sizes and suffix(name) in TABLES):
                needed.add(name)
        selected = needed.intersection(tracked)
        if selected:
            read_index(root, snapshot, selected)
        if CONFIG.as_posix() in tracked:
            config = load_config(snapshot)
        found = inspect_files(snapshot, config, tracked, names, sizes)
        return list(dict.fromkeys(found + log_problems(root)))


def inspect_files(root, config, everything, names, sizes):
    raw = root / config["raw"]
    limit = float(config.get("max_file_mb", 50))
    found = []
    dictionary = tables(root)
    for name in names:
        path = root / name
        if inside(path, raw):
            found.append(f"{name} is raw data, which stays out of git. Ask the researcher to unstage it "
                         f"and check that {config['raw']}/ is in .gitignore.")
            continue
        size = (sizes[name] if sizes else path.stat().st_size) / MEGABYTE
        if size > limit:
            found.append(f"{name} has {size:.1f} MB, more than the {limit:g} MB that {CONFIG} allows: large files "
                         "belong in an archive such as OSF or Zenodo, or in the raw data folder.")
        kind = suffix(name)
        fields = header(path) if kind in TABLES else None
        if not reviewed(name, config):
            personal = sorted({WORD.sub("_", x.lower()).strip("_") for x in fields or []} & PERSONAL)
            if kind in BINARY_TABLES:
                reason = "cannot be checked for personal data automatically"
            elif personal:
                reason = f"has columns that may hold personal data ({', '.join(personal)})"
            elif kind in RECORDINGS and config.get("personal_data", True):
                reason = "is a recording, and recordings of people are personal data"
            else:
                reason = ""
            if reason:
                found.append(f'{name} {reason}. Ask the researcher to check it. Only they can add it to '
                             f'"reviewed" in {CONFIG} if it may be shared.')
        if kind in DATA and name.startswith("data/"):
            found.extend(compare(name, fields, dictionary))
    project = [name for name in everything if not inside(root / name, raw)]
    return found + dependencies(root, project) + log_problems(root) + validated(root)


def log_problems(root):
    found = []
    missing = unexplained(read_rows(root))
    if missing:
        found.append(f"{LOG} has sessions without a purpose ({', '.join(missing)}): record what this session did "
                     "with `python3 tools/ai_log.py purpose \"...\" --session ID`. For sessions you did not take part "
                     "in, write \"not recorded\".")
    return found


def main(argv):
    parser = argparse.ArgumentParser(description="Check the project before a commit.")
    parser.add_argument("--all", action="store_true",
                        help="check every project file (the default checks only staged files)")
    args = parser.parse_args(argv)
    found = problems(ROOT, "all" if args.all else "staged")
    print("\n".join(f"- {problem}" for problem in found) or "No problems found.")
    return 1 if found else 0


if __name__ == "__main__":
    entry(main)
