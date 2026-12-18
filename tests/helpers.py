"""What the tests share: temporary folders, projects made with new_project.R, and the scripts run the way the
agents run them, as separate programs with JSON on standard input."""
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "linguistics-agents"
NEW_PROJECT = SKILL / "scripts" / "new_project.R"
RSCRIPT = shutil.which("Rscript")
if os.name == "nt":
    bin_dir = subprocess.check_output([RSCRIPT, "--vanilla", "-e", "cat(R.home('bin'))"], encoding="utf-8")
    RSCRIPT = Path(bin_dir) / "Rscript.exe"


def writable_again(function, path, _):
    """Lets the cleanup remove read-only raw data on Windows, which refuses to delete read-only files."""
    os.chmod(path, stat.S_IWRITE | stat.S_IREAD)
    function(path)


def folder(case):
    """A temporary folder by its resolved path, removed when the test ends."""
    path = Path(tempfile.mkdtemp()).resolve()
    case.addCleanup(shutil.rmtree, path, onerror=writable_again)
    return path


def environment(home):
    """The environment of a program run with a home folder of its own, so no real settings or sessions are read,
    and with a git identity, so commits work."""
    return dict(os.environ, HOME=str(home), USERPROFILE=str(home), GIT_CONFIG_NOSYSTEM="1",
                GIT_AUTHOR_NAME="Test", GIT_AUTHOR_EMAIL="test@example.org", GIT_COMMITTER_NAME="Test",
                GIT_COMMITTER_EMAIL="test@example.org")


def run(args, env, cwd=None, stdin=""):
    script = Path(args[0])
    if script.suffix == ".R":
        command = [RSCRIPT, "--vanilla", script.with_name("run.R"), script.stem, *args[1:]]
    else:
        command = [sys.executable, *args]
    return subprocess.run(list(map(str, command)), input=stdin, capture_output=True, text=True,
                          encoding="utf-8", env=env, cwd=cwd)


def project(case, *flags, name="vowel_study"):
    """A new project made with new_project.R, and the environment to run its tools in."""
    base = folder(case)
    home = base / "home"
    home.mkdir()
    env = environment(home)
    root = base / name
    done = run([NEW_PROJECT, root, *flags], env)
    case.assertEqual(done.returncode, 0, done.stderr)
    return root, env


def hook(root, env, harness, event):
    """Runs the project's hook as a tool does, with the event as JSON on standard input."""
    return run([root / "tools" / "hook.R", harness], env, cwd=root, stdin=json.dumps({"cwd": str(root), **event}))


def git(root, env, *args):
    return subprocess.run(["git", *args], cwd=root, env=env, capture_output=True, text=True, check=True).stdout


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def configure(root, **changes):
    """Changes settings in the project's tools/config.json."""
    path = root / "tools" / "config.json"
    config = json.loads(path.read_text(encoding="utf-8"))
    config.update(changes)
    path.write_text(json.dumps(config), encoding="utf-8")


def snapshot(root):
    """Every file of a folder outside .git, with its content."""
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in sorted(root.rglob("*"))
            if p.is_file() and ".git" not in p.relative_to(root).parts}
