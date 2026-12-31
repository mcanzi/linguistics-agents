"""Hermes 1.1.2 tool arguments and an optional run through its plugin manager and file tools."""
import json
import os
import shutil
import subprocess
import unittest
from pathlib import Path, PureWindowsPath

from tests.helpers import HARNESSES, NEW_PROJECT, PLUGIN, configure, git, project, run, snapshot, write
from tests.test_hook import HookCase, rows, tool_call


class HermesTest(HookCase):
    def setUp(self):
        self.root, self.env = project(self, name="étude one")
        self.raw = "data/raw/sample.csv"
        write(self.root / self.raw, "speaker\nInvented\n")

    def test_setup_and_update(self):
        local = write(self.root / ".hermes/plugins/other/plugin.yaml", "name: other")
        profile = write(Path(self.env["HOME"]) / ".hermes/config.yaml", "plugins: {enabled: [other]}")
        configure(self.root, skill_version="1.0.1")
        command = [NEW_PROJECT, self.root, "--harness", "hermes"]
        before = snapshot(self.root)
        self.assertIn("--update", run(command, self.env).stderr)
        self.assertEqual(snapshot(self.root), before)
        done = run(command + ["--update"] + [word for name in HARNESSES for word in ("--harness", name)], self.env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("plugin", done.stdout)
        config = json.loads((self.root / "tools/config.json").read_text())
        self.assertCountEqual(config["harnesses"], HARNESSES)
        before = snapshot(self.root)
        for args in (command, [NEW_PROJECT, self.root, "--update"]):
            self.assertEqual(run(args, self.env).returncode, 0)
            self.assertEqual(snapshot(self.root), before)
        self.assertEqual(local.read_text(), "name: other")
        self.assertEqual(profile.read_text(), "plugins: {enabled: [other]}")
        doctor = run(["tools/workflow", "doctor"], self.env, cwd=self.root)
        self.assertEqual(doctor.returncode, 0, doctor.stderr)
        self.assertIn("hermes requested", doctor.stdout)
        self.assertIn("No session ID logged", doctor.stdout)
        self.assertIn("plugin", doctor.stdout)
        self.assertNotIn("hermes configured", doctor.stdout)

    def test_files_and_commands(self):
        for name, args in [
            ("read_file", dict(path=self.raw)), ("read_file", dict(path="data/raw")), ("search_files", dict(pattern="sample", target="files")),
            ("search_files", dict(path="data", pattern="speaker")),
            ("search_files", dict(path="  ", pattern="speaker")), ("write_file", dict(path=self.raw)),
            ("patch", dict(path="tools/config.json", old_string="true", new_string="false")),
            ("terminal", dict(command="head sample.csv", workdir=str(self.root / "data/raw"))),
            ("terminal", dict(command="git reset --hard")), ("execute_code", dict(code=f"open('{self.raw}')")),
            ("vision_analyze", dict(image_url="data/raw/image.png")),
            ("video_analyze", dict(video_url=str(self.root / "data/raw/video.mp4"))),
            ("video_analyze", dict(video_url="file://" + str(self.root / "data/raw/video.mp4"))),
            ("image_generate", dict(image_url=" FILE://" + str(self.root / "data/raw/pic.png") + " ")),
            ("video_generate", dict(reference_audio_urls=["audio.wav", "data/raw/token.wav"])),
            ("text_to_speech", dict(output_path="data/raw/audio.wav")),
            ("read_file", {}), ("terminal", {}), ("execute_code", {}), ("patch", {})]:
            with self.subTest(name=name, args=args):
                self.assertRefused("hermes", tool_call(name, **args))
        for name, args in [
            ("read_file", dict(path="README.md")), ("search_files", dict(path="analysis", pattern="x")),
            ("write_file", dict(path="analysis/test.R")), ("execute_code", dict(code="print(2 ** 3)")),
            ("image_generate", dict(prompt="landscape")), ("video_generate", dict(image_url="https://example.org/a")),
            ("terminal", dict(command="git status")), ("patch", dict(patch="*** Add File: out.txt\n+ok"))]:
            with self.subTest(name=name):
                self.assertRefused("hermes", tool_call(name, **args), False)
        git(self.root, self.env, "add", "-f", self.raw)
        error = self.assertRefused("hermes", tool_call("terminal", command="git commit -m Study"))
        self.assertIn("is raw data", error)

    def test_studies_with_spaces_and_a_shared_prefix(self):
        other = self.root.with_name("Other study")
        prefix = self.root.with_name("étude")
        write(other / self.raw, "Other study")
        prefix.mkdir()
        configure(self.root, personal_data=False)
        for command, refused in (("head '../Other study/data/raw/sample.csv'", True),
                                 (f'head "{self.root}/README.md"', False)):
            with self.subTest(command=command):
                event = tool_call("terminal", command=command)
                self.assertRefused("hermes", dict(event, other_projects=[str(other), str(prefix)]), refused)

    def test_windows_study_paths(self):
        other = self.root.with_name("Other study")
        write(other / self.raw, "Other study")
        read = tool_call("read_file", path=str(other / self.raw))
        event = dict(read, other_projects=[str(PureWindowsPath(other))])
        self.assertIn("workspace", self.assertRefused("hermes", event))
        outside = str(PureWindowsPath(self.root.parent))
        move = tool_call("terminal", command="mv -n export.csv data/raw/")
        self.assertIn(f"runs in {outside}, outside the project", self.assertRefused("hermes", dict(move, cwd=outside)))
        copy = tool_call("terminal", command="rsync -a --exclude=data/raw/ ./ ../copy/")
        for cwd in (str(PureWindowsPath(self.root)), self.root.as_posix() + "/"):
            with self.subTest(cwd=cwd):
                self.assertRefused("hermes", dict(copy, cwd=cwd), False)

    def test_decimal_conversion(self):
        self.assertRefused("hermes", tool_call("execute_code", code="text = '1,5'.replace(',', '.')"), False)

    def test_python_file_handle(self):
        code = "with open('README.md') as f:\n    print(len(f.read()))"
        self.assertRefused("hermes", tool_call("execute_code", code=code), False)

    def test_nonpersonal_reads_and_protected_writes(self):
        configure(self.root, personal_data=False)
        self.assertRefused("hermes", tool_call("read_file", path=self.raw), False)
        for header in ("Move File: data/raw/sample.csv -> other", "Move File: other -> tools/run.R",
                       "Delete File:data/raw/sample.csv", "Update File: tools/config.json"):
            body = "*** Begin Patch\n*** Add File: new\n+x\n***" + header + "\n*** End Patch"
            self.assertRefused("hermes", tool_call("patch", patch=body))
        for code in ("open('data/raw/sample.csv', 'w')", "Path('tools/run.R').unlink()",
                     "shutil.copy('backup.json', 'tools/config.json')"):
            self.assertRefused("hermes", tool_call("execute_code", code=code))
        self.assertRefused("hermes", tool_call("execute_code", code=f"open('{self.raw}').read()"), False)

    @unittest.skipUnless(os.getenv("HERMES_PYTHON"), "set HERMES_PYTHON to the Hermes interpreter")
    def test_plugin_in_hermes(self):
        root, _ = project(self, "--harness", "hermes", name="étude one")
        other, _ = project(self, "--harness", "hermes", name="second")
        write(other / self.raw, "Other study")
        home = self.root.parent / "isolated"
        hermes = home / ".hermes"
        shutil.copytree(PLUGIN, hermes / "plugins" / PLUGIN.name)
        write(hermes / "config.yaml", json.dumps({"plugins": {
            "enabled": [PLUGIN.name], "entries": {PLUGIN.name: {"settings": {"projects": [root.as_posix() + "/", other.as_posix()]}}}}}))
        env = dict(HOME=str(home), USERPROFILE=str(home), PATH=os.environ["PATH"], HERMES_HOME=str(hermes),
                   TERMINAL_CWD=str(root), TERMINAL_ENV="local",
                   PYTHONPATH=os.getenv("HERMES_SOURCE", ""), PYTHONDONTWRITEBYTECODE="1")
        if os.name == "nt":
            env["SystemRoot"] = os.environ["SystemRoot"]
        probe = """
import sys
from pathlib import Path
from agent.runtime_cwd import set_session_cwd
from hermes_cli.plugins import discover_plugins, invoke_hook
from model_tools import handle_function_call
from tools.terminal_tool import record_session_cwd
root, other = map(Path, sys.argv[1:])
ids = dict(session_id="test", task_id="research")
discover_plugins()
def start(folder):
    set_session_cwd(str(folder))
    return str(invoke_hook("pre_llm_call", model="test-model", user_message="invented", **ids))
assert "ai_log" not in start(Path.cwd())
assert not (root / "ai_usage.csv").read_text().splitlines()[1:]
alias = root.with_name(root.name.upper())
for folder in (alias if alias.exists() else root, root):
    reply = start(folder)
    assert "ai_log" in reply and "test" in reply, reply
def call(name, **args):
    return handle_function_call(name, args, **ids)
record_session_cwd("research", str(root))
reply = call("read_file", path=str(other / "data/raw/sample.csv"))
assert "workspace" in reply and "Other study" not in reply, reply
for name, args in [
    ("vision_analyze", dict(image_url=str(other / "data/raw/sample.png"))),
    ("patch", dict(patch=f"*** Add File: {other}/tools/new.txt\\n+x")),
    ("terminal", dict(command=f"head '{other}/data/raw/sample.csv'")),
]:
    reply = invoke_hook("pre_tool_call", tool_name=name, args=args, **ids)
    assert "workspace" in str(reply), reply
record_session_cwd("research", str(other))
reply = call("write_file", path="tools/new.txt", content="bad")
assert "workspace" in reply, reply
record_session_cwd("research", str(root))
reply = call("write_file", path="output/ok.txt", content="safe")
assert (root / "output/ok.txt").is_file(), reply
assert "safe" in call("read_file", path="output/ok.txt")
reply = call("terminal", command="cd data && pwd")
assert "data" in reply, reply
reply = call("read_file", path="raw/sample.csv")
assert "personal data" in reply and "Invented" not in reply, reply
reply = call("patch", patch="*** Move File: raw/sample.csv -> out.csv")
assert "never changed" in reply, reply
reply = call("write_file", path="raw/new.txt", content="bad")
assert "never changed" in reply, reply
record_session_cwd("research", str(root))
reply = call("terminal", command="echo bad > tools/no.txt")
assert "researcher" in reply, reply
(root / "tools/config.json").write_text("{")
assert "JSON" in call("write_file", path="output/invalid.txt", content="bad")
(root / "tools/run.R").rename(root / "tools/missing.R")
assert "error" in call("write_file", path="output/failed.txt", content="bad")
"""
        write(root / self.raw, "speaker\nInvented\n")
        result = subprocess.run([os.environ["HERMES_PYTHON"], "-c", probe, root, other], cwd=self.root,
                                env=env, capture_output=True, text=True, timeout=90)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual((root / self.raw).read_text(), "speaker\nInvented\n")
        self.assertEqual((root / "output/ok.txt").read_text(), "safe")
        for path in ("data/raw/new.txt", "tools/no.txt", "output/invalid.txt", "output/failed.txt"):
            self.assertFalse((root / path).exists())
            self.assertFalse((self.root / path).exists())
        self.assertFalse((other / "tools/new.txt").exists())
        self.assertEqual(rows(other), [])
        self.assertEqual(rows(self.root), [])
        [row] = rows(root)
        self.assertEqual((row["tool"], row["model"], row["session"]), ("Hermes Agent", "test-model", "test"))
