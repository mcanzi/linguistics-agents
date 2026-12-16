"""Preview or check a study, diagnose a project, reproduce results or prepare a local archive."""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from contextlib import contextmanager
from pathlib import Path
from stat import S_IWUSR

import ai_log
from anonymous import identifying
from check_project import inspect_files, problems
from common import (CONFIG, DECISIONS, HOOKS, LOG, ROOT, TOOL_PATHS, ProjectError, entry, git, has_git,
                    hook_groups, inside, load_config, local, managed_hook, raw_checks)
from dependencies import dependencies
from evidence import manuscript, registration
from study import PLAN, checksum, difference, read_plan, study_files

RECORDS = ("LICENSE", LOG.as_posix(), CONFIG.as_posix(), *TOOL_PATHS)
RESTORE = """
libraries <- .libPaths()
renv::load(project = getwd(), quiet = TRUE)
lock <- renv::lockfile_read()
current <- as.character(getRversion())
message("Running R ", current)
if (current != lock$R$Version) {
    mismatch <- paste0("renv.lock specifies R ", lock$R$Version, ". Running R ", current, ".")
    if (!identical(commandArgs(trailingOnly = TRUE), "example")) stop(mismatch)
    warning(mismatch, " Continuing the teaching example with the same package and result checks.", call. = FALSE)
}
if (length(lock$Packages)) {
    renv::hydrate(packages = names(lock$Packages), sources = libraries, prompt = FALSE, report = FALSE)
}
if (identical(lock$Packages$renv$Version, as.character(getNamespaceVersion("renv")))) {
    stopifnot(file.copy(find.package("renv", lib.loc = libraries), renv::paths$library(), recursive = TRUE))
}
renv::restore(prompt = FALSE, strict = TRUE)
for (pkg in lock$Packages) {
    if (packageVersion(pkg$Package) != pkg$Version) stop("Version mismatch for ", pkg$Package)
}
"""


def setup_steps(plan):
    """Package restoration commands, in the order they run before the study."""
    if "renv.lock" in plan["files"]:
        yield "renv restore", ["Rscript", "--vanilla", "-e", RESTORE]
    if "uv.lock" in plan["files"]:
        command = ["uv", "sync", "--locked"]
        yield " ".join(command), command


def doctor(config):
    repository = has_git(ROOT)
    issues = raw_checks(ROOT, config) if repository else []
    print("Python", sys.version.split()[0])
    if repository and not git(ROOT, "remote").strip():
        print("No Git remote: the history exists only on this computer. Back up the project folder.")
    for name in TOOL_PATHS:
        if not (ROOT / name).is_file():
            issues.append(f"Missing {name}. Run new_project.py --update.")
    harnesses = config.get("harnesses", []) if repository else []
    sessions = {row["tool"]: row["date"] for row in ai_log.read_rows(ROOT) if row["session"]}
    if not harnesses:
        print("No hooks requested. Log sessions manually.")
    for harness in harnesses:
        path = local(HOOKS[harness].as_posix())
        try:
            hooks = json.loads(path.read_text(encoding="utf-8"))["hooks"]
            complete = isinstance(hooks, dict) and all(
                any(managed_hook(handler, harness) for group in hook_groups(hooks, event, path)
                    for handler in group["hooks"])
                for event in ("SessionStart", "PreToolUse", "Stop"))
        except (FileNotFoundError, ValueError, KeyError, TypeError):
            complete = False
        if complete:
            last = sessions.get(ai_log.TOOLS[harness])
            evidence = f"Last logged session dated {last}." if last else "No session ID logged yet."
            print(f"{harness} configured. {evidence} Confirm the current session ID at startup.")
        else:
            issues.append(f"Check {path.relative_to(ROOT)} or run new_project.py --update.")
    programs = set()
    if (ROOT / PLAN).is_file():
        plan = read_plan(config)
        files = plan["files"]
        issues.extend(dependencies(ROOT, files, study=True))
        programs = {args[0] for args in plan["steps"].values()} - {"python", "python3"}
        programs.update(command[0] for _, command in setup_steps(plan))
    else:
        print("No study.json yet. Add one before reproducing results.")
        language = config.get("language")
        if language in ("r", "both"):
            programs.add("Rscript")
        if language in ("python", "both"):
            programs.add("uv")
    for program in sorted(programs):
        if not shutil.which(program):
            issues.append(f"Missing executable: {program}")
        elif program == "Rscript" and subprocess.run(
                [program, "--vanilla", "-e", 'quit(status = !requireNamespace("renv", quietly = TRUE))']).returncode:
            issues.append("Install renv in R.")
    return issues


def review_files(plan, config):
    return {name for name in study_files(plan).union(RECORDS) if not inside(local(name), ROOT / config["raw"])}


def verify(plan, config):
    repository = has_git(ROOT)
    files = review_files(plan, config)
    issues = problems(ROOT, "all", files) if repository else []
    sources = plan["files"]
    for name in sources + [x["path"] for x in plan["results"].values()]:
        if not local(name).is_file() or not local(name).stat().st_size:
            issues.append(f"Missing or empty file: {name}")
    for name, info in plan["inputs"].items():
        if not local(name).is_file():
            issues.append(f"Missing input: {name}. Follow the access instructions in README.md.")
        elif checksum(local(name)) != info["sha256"]:
            issues.append(f"Checksum mismatch: {name}")
    if not repository and not issues:
        files = [name for name in files if (ROOT / name).is_file()]
        issues.extend(inspect_files(ROOT, config, files, files, {}))
    if not issues:
        issues.extend(dependencies(ROOT, sources, study=True))
    decisions = ROOT / DECISIONS
    record = decisions.read_text(encoding="utf-8").strip() if decisions.is_file() else ""
    if not record or record.endswith("---|"):
        issues.append("Record analytic decisions in decisions.md.")
    if not issues:
        issues.extend(registration(plan, ROOT, record))
        issues.extend(manuscript(plan, ROOT))
    return issues


def run_step(args, folder, env, label, private):
    print(f"Running {label}", flush=True)
    streams = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) if private else {}
    done = subprocess.run(args, cwd=folder, env=env, **streams)
    if done.returncode:
        advice = " Review this step locally outside the agent." if private else ""
        raise ProjectError(f"{label} failed with status {done.returncode}. No results verified.{advice}")


@contextmanager
def reproduction_folder():
    """Unlock renv's directories before older Python cleanup can change linked packages."""
    with tempfile.TemporaryDirectory() as temp:
        folder = Path(temp).resolve()
        sandbox = folder / "renv/sandbox"
        try:
            yield folder, sandbox
        finally:
            if sandbox.resolve() == sandbox:
                for directory, _, _ in os.walk(sandbox):
                    mode = os.stat(directory).st_mode
                    if not mode & S_IWUSR:
                        os.chmod(directory, mode | S_IWUSR)


def example_inputs(plan, config):
    examples = config.get("example_inputs", {})
    if not isinstance(examples, dict):
        raise ProjectError(f"Check example_inputs in {CONFIG}.")
    if config.get("personal_data", True):
        return set()
    return {name for name, info in plan["inputs"].items() if examples.get(name) == info["sha256"]}


def reproduce(plan, config):
    private = config.get("personal_data", True)
    with reproduction_folder() as (folder, sandbox):
        for name in [*plan["files"], *plan["inputs"]]:
            destination = local(name, folder)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(local(name), destination)
        for result in plan["results"].values():
            local(result["path"], folder).parent.mkdir(parents=True, exist_ok=True)
        env = os.environ.copy()
        for key in ("PYTHONPATH", "VIRTUAL_ENV", "RENV_PROJECT", "UV_PROJECT_ENVIRONMENT"):
            env.pop(key, None)
        for label, command in setup_steps(plan):
            restoring_r = command[0] == "Rscript"
            if restoring_r:
                if not env.get("CI") and example_inputs(plan, config) == plan["inputs"].keys():
                    command.append("example")
                env["RENV_PATHS_SANDBOX"] = str(sandbox)
                env["RENV_CONFIG_CACHE_ENABLED"] = "FALSE"
            run_step(command, folder, env, label, private)
            if restoring_r:
                profile = folder / ".reproduce.Rprofile"
                profile.write_text('renv::load(project = Sys.getenv("STUDY_ROOT"), quiet = TRUE)\n', encoding="utf-8")
                env.update(R_PROFILE_USER=str(profile), STUDY_ROOT=str(folder))
            else:
                bin_dir = folder / ".venv" / ("Scripts" if os.name == "nt" else "bin")
                env["PATH"] = str(bin_dir) + os.pathsep + env["PATH"]
                env["VIRTUAL_ENV"] = str(bin_dir.parent)
                env["QUARTO_PYTHON"] = str(bin_dir / ("python.exe" if os.name == "nt" else "python"))
        produced = {}
        last_step = next(reversed(plan["steps"]))
        for step, args in plan["steps"].items():
            outputs = {key: result for key, result in plan["results"].items() if result["step"] == step}
            for result in outputs.values():
                if local(result["path"], folder).exists():
                    raise ProjectError(f"Output {result['path']} already exists before {step}. Check its step.")
            if args[0] in ("python", "python3") and "uv.lock" in plan["files"]:
                args = [env["QUARTO_PYTHON"], *args[1:]]
            run_step(args, folder, env, step, private)
            issues = []
            for key, result in outputs.items():
                name = result["path"]
                actual = local(name, folder)
                if not actual.is_file():
                    raise ProjectError(f"{step}: missing output {name}")
                change = difference(local(name), actual, result)
                if change:
                    issues.append(f"{step}: {key} ({name}): {change}")
                elif step != last_step:
                    produced[name] = checksum(actual)
            if issues:
                return issues
        for name, digest in produced.items():
            path = local(name, folder)
            if not path.is_file() or checksum(path) != digest:
                raise ProjectError(f"A later step changed or removed {name}.")
        issues = manuscript(plan, folder)
        if issues:
            return issues
        for key, result in plan["results"].items():
            print(f"Matched {key} ({result['path']})")
        return []


def archive(plan, config, destination, hide=None):
    """Include a raw example input only if its verified checksum still matches the distributed study."""
    names = sorted(review_files(plan, config) | example_inputs(plan, config))
    issues = [f"Missing archive file: {n}" for n in names if not local(n).is_file()]
    if issues:
        return issues
    if destination is not None and (destination.suffix.lower() != ".zip" or
                                    inside(destination.resolve(), ROOT / config["raw"])):
        raise ProjectError("Choose a new .zip file outside the raw data folder.")
    if destination is None:
        print("Review these files before creating the archive with --output FILE.zip:")
        print("\n".join(names))
        return identifying(names, hide) if hide is not None else []
    with zipfile.ZipFile(destination, "x", compression=zipfile.ZIP_DEFLATED) as package:
        for name in names:
            package.write(local(name), name)
    print(f"Created {destination}. Review permissions and contents before sharing.")
    return []


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["preview", "doctor", "check", "reproduce", "archive"])
    parser.add_argument("folder", nargs="?", type=Path, help="preview a study in another folder without running it")
    parser.add_argument("--output", type=Path, help="create a new local archive after review")
    parser.add_argument("--fingerprint", nargs="+", help="print SHA256 values for project inputs")
    parser.add_argument("--anonymous", action="store_true",
                        help="search the archive for names, email addresses and paths that identify the authors")
    parser.add_argument("--hide", action="append", default=[], metavar="TEXT",
                        help="search for an additional name or word with --anonymous, such as an institution")
    args = parser.parse_args(argv)
    if args.folder and args.command != "preview":
        parser.error("Only preview accepts a study folder.")
    if (args.anonymous or args.hide) and args.command != "archive":
        parser.error("--anonymous and --hide are for archive only")
    if args.hide and not args.anonymous:
        parser.error("--hide needs --anonymous")
    if args.anonymous and args.output:
        parser.error("Review the --anonymous report first, then create the archive with --output.")
    if args.fingerprint:
        if args.command != "check" or args.output:
            parser.error("--fingerprint belongs to check")
        for name in args.fingerprint:
            print(checksum(local(name)), name)
        return 0
    if args.output and args.command != "archive":
        parser.error("--output is for archive only")
    if args.command == "preview":
        root = args.folder.expanduser().resolve() if args.folder else ROOT
        plan = read_plan(load_config(root), root)
        preview = {key: plan[key] for key in ("files", "steps", "results", "hypotheses", "claims") if key in plan}
        preview["inputs"] = list(plan["inputs"])
        preview["setup"] = [label for label, _ in setup_steps(plan)]
        print(json.dumps(preview, indent=2))
        return 0
    config = load_config(ROOT)
    if args.command == "doctor":
        issues = doctor(config)
    elif args.command == "check" and not (ROOT / PLAN).exists():
        issues = problems(ROOT, "all")
        print("No study.json. Only project files checked.")
    else:
        plan = read_plan(config)
        issues = verify(plan, config)
        if not issues and args.command == "reproduce":
            issues = reproduce(plan, config)
        elif not issues and args.command == "archive":
            issues = archive(plan, config, args.output, args.hide if args.anonymous else None)
    if issues:
        print("\n".join(issues))
        return 1
    print(f"{args.command} completed.")
    return 0


if __name__ == "__main__":
    entry(main)
