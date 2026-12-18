"""Compare the R branch with the Python skill from a Git revision."""
import json
import statistics
import subprocess
import sys
import time
from collections import defaultdict

from tests.helpers import SKILL, environment, folder, git, run, write
from tests.test_hook import shell
from tests.test_references import ReferencesTest, record


def compare(revision, rounds=7):
    case = ReferencesTest()
    try:
        case.setUp()
        case.answer("10.1000/test", (200, record("Test", 2020), {}))
        base = folder(case)
        env = environment(base)
        source = SKILL.relative_to(SKILL.parents[1])
        bundle = base / "baseline.tar"
        subprocess.run(["git", "archive", "-o", bundle, revision, str(source)], check=True)
        subprocess.run(["tar", "-xf", bundle, "-C", base], check=True)
        times = defaultdict(lambda: defaultdict(list))
        versions = [("py", base / source), ("R", SKILL)]
        for trial in range(rounds + 1):
            for extension, skill in versions:
                root = base / f"study{trial}{extension}"

                def measure(label, script, *args, event=None):
                    setup = script == "new_project"
                    scripts = skill / "scripts" if setup else root / "tools"
                    data = json.dumps(dict(event, cwd=str(root))) if event else ""
                    command = [scripts / f"{script}.{extension}", *args]
                    start = time.perf_counter()
                    done = run(command, env, base if setup else root, data)
                    elapsed = (time.perf_counter() - start) * 1000
                    if done.returncode:
                        raise RuntimeError(f"{label}: {done.stdout}{done.stderr}")
                    if trial:
                        times[label][extension].append(elapsed)

                measure("Setup", "new_project", root, "--example", "agreement", "--harness", "codex")
                session = {"session_id": "s1"}
                measure("SessionStart", "hook", "codex", event=dict(session, hook_event_name="SessionStart"))
                measure("Tool call", "hook", "codex", event=shell("git status"))
                measure("Purpose", "ai_log", "purpose", "test", "--session", session["session_id"])
                measure("Stop", "hook", "codex", event=dict(session, hook_event_name="Stop"))
                git(root, env, "add", "README.md", "ai_usage.csv")
                measure("Commit hook", "hook", "codex", event=shell("git commit -m test"))
                measure("Staged files", "check_project")
                measure("Disclosure", "ai_log", "disclosure")
                for action in ("preview", "doctor", "check", "reproduce"):
                    measure(action.capitalize(), "workflow", action)
                measure("Archive", "workflow", "archive", "--output", base / f"{root.name}.zip")
                write(root / "paper/test.bib", "@article{a,title={Test},year={2020},doi={10.1000/test}}")
                measure("References", "references", "--resolver", case.url, "paper/test.bib")
            versions.reverse()
        print("| Command | Python (ms) | R (ms) | R minus Python (ms) |")
        print("|---|---:|---:|---:|")
        for label, samples in times.items():
            python, r = (round(statistics.median(samples[key])) for key in ("py", "R"))
            print(f"| {label} | {python} | {r} | {r - python:+} |")
    finally:
        case.doCleanups()


if __name__ == "__main__":
    compare(sys.argv[1])
