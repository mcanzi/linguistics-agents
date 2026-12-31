"""What the tests share: temporary folders, projects made with new_project, and the scripts run the way the
agents run them, as separate programs with JSON on standard input."""
import json
import os
import shutil
import stat
import subprocess
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "linguistics-agents"
PLUGIN = SKILL / "assets/hooks/linguistics-agents"
HARNESSES = ("claude-code", "codex", "posit-assistant", "pi", "hermes")
NEW_PROJECT = SKILL / "scripts" / "new_project"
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


def without_language(env):
    """The environment of a program started from the desktop, which sets no language and so no encoding."""
    return {key: value for key, value in env.items() if key != "LANG" and not key.startswith("LC_")}


def run(args, env, cwd=None, stdin=""):
    """Runs a script. A path without a suffix names a script of the skill."""
    script = Path(args[0])
    if not script.suffix:
        command = [RSCRIPT, "--vanilla", script.with_name("run.R"), script.stem, *args[1:]]
    else:
        command = [RSCRIPT, "--vanilla", script, *args[1:]]
    return subprocess.run(list(map(str, command)), input=stdin, capture_output=True, text=True,
                          encoding="utf-8", env=env, cwd=cwd)


def tool_command(name):
    """The shell command an agent runs for a project tool."""
    return f"Rscript --vanilla tools/run.R {name}"


def project(case, *flags, name="vowel_study"):
    """A new project made with new_project, and the environment to run its tools in."""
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
    return run([root / "tools" / "hook", harness], env, cwd=root, stdin=json.dumps({"cwd": str(root), **event}))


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
