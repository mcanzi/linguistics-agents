import hashlib
import json
import shutil
import sys
import zipfile
import unittest

from tests.helpers import NEW_PROJECT, SKILL, hook, project, run, snapshot, write


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        self.root, self.env = project(self, "--harness", "codex")

    def command(self, *args):
        return run(["tools/workflow.py", *args], self.env, cwd=self.root)

    def test_update_recovers_hooks_without_flags(self):
        hooks = self.root / ".codex/hooks.json"
        write(hooks, '{"custom": 1}')
        done = run([NEW_PROJECT, self.root, "--update"], self.env)
        self.assertEqual(done.returncode, 0, done.stderr)
        settings = json.loads(hooks.read_text())
        self.assertEqual(settings["custom"], 1)
        self.assertIn("SessionStart", settings["hooks"])

    def test_warn_about_unignored_raw(self):
        ignore = write(self.root / ".gitignore", "*.log\n")
        done = run([NEW_PROJECT, self.root], self.env)
        self.assertIn("data/raw/ is not ignored", done.stdout)
        self.assertEqual(ignore.read_text(), "*.log\n")

    def test_hook_lifecycle(self):
        for harness in ("posit-assistant", "codex", "claude-code"):
            root, env = project(self, "--harness", harness, "--example", "corpus")
            self.assertIn("configured", run(["tools/workflow.py", "doctor"], env, cwd=root).stdout)
            event = {"session_id": "sample", "hook_event_name": "SessionStart"}
            self.assertIn("sample", hook(root, env, harness, event).stdout)
            status = run(["tools/workflow.py", "doctor"], env, cwd=root)
            self.assertIn("Last logged session", status.stdout)
            self.assertIn("without a purpose", run(["tools/workflow.py", "check"], env, cwd=root).stdout)
            run(["tools/ai_log.py", "purpose", "evaluate labels", "--session", "sample"], env, cwd=root)
            event["hook_event_name"] = "Stop"
            self.assertEqual(hook(root, env, harness, event).returncode, 0)
            self.assertEqual(run(["tools/workflow.py", "check"], env, cwd=root).returncode, 0)

    def test_doctor_checks_the_files_declared_for_reproduction(self):
        root, env = project(self, "--example", "corpus")
        path = root / "study.json"
        plan = json.loads(path.read_text())
        plan["files"].remove("uv.lock")
        write(path, json.dumps(plan))
        done = run(["tools/workflow.py", "doctor"], env, cwd=root)
        self.assertIn("uv.lock", done.stdout)

    def test_broken_settings(self):
        write(self.root / ".codex/hooks.json", "{}")
        self.assertIn("hooks.json", self.command("doctor").stdout)

    def study(self):
        write(self.root / "decisions.md", "Use one observation per speaker.")
        write(self.root / "LICENSE", "Synthetic test data.")
        write(self.root / "data/raw/input.txt", "a")
        write(self.root / "table.csv", "estimate\n1.0\n")
        write(self.root / "analysis.txt", "import pathlib\npathlib.Path('table.csv').write_text('estimate\\n1.001\\n')")
        self.plan = dict(files=["analysis.txt"],
                         inputs={"data/raw/input.txt": dict(source="simulation", version="1",
                                                            sha256=hashlib.sha256(b"a").hexdigest())},
                         steps={"calculate": [sys.executable, "analysis.txt"]},
                         results={"mean": dict(path="table.csv", step="calculate", atol=0.01)})
        self.save()

    def save(self):
        write(self.root / "study.json", json.dumps(self.plan))

    def test_preview_from_a_trusted_copy_needs_no_data_or_project_programs(self):
        self.study()
        (self.root / "data/raw/input.txt").rename(self.root / "withheld.txt")
        self.plan["steps"]["calculate"].append("argument with spaces")
        self.save()
        write(self.root / "tools/workflow.py", "raise SystemExit(7)")
        before = snapshot(self.root)
        for _ in range(2):
            done = run([SKILL / "scripts/workflow.py", "preview", self.root], dict(self.env, PATH=""))
            self.assertEqual(done.returncode, 0, done.stderr)
            preview = json.loads(done.stdout)
            self.assertEqual(preview["steps"], self.plan["steps"])
            self.assertEqual(preview["inputs"], ["data/raw/input.txt"])
            self.assertEqual(preview["results"], self.plan["results"])
            self.assertEqual(snapshot(self.root), before)

    def test_preview_rejects_broken_plans_and_wrong_options(self):
        self.study()
        self.assertNotEqual(self.command("check", self.root).returncode, 0)
        self.assertNotEqual(self.command("preview", "--output", "result.zip").returncode, 0)
        self.plan["steps"]["calculate"] = []
        self.save()
        done = self.command("preview")
        self.assertIn("needs a command", done.stderr)
        self.assertEqual(done.stdout, "")

    def test_rebuild_isolated_and_tolerance(self):
        self.study()
        for _ in range(2):
            done = self.command("reproduce")
            self.assertIn("Matched mean", done.stdout, done.stderr)
        self.assertEqual((self.root / "table.csv").read_text(), "estimate\n1.0\n")
        self.plan["results"]["mean"]["atol"] = 0.0001
        self.save()
        self.assertIn("row 2, column 1", self.command("reproduce").stdout)
        write(self.root / "analysis.txt", "pass")
        self.assertIn("missing output", self.command("reproduce").stderr)
        write(self.root / "analysis.txt", "raise SystemExit(7)")
        self.assertIn("failed with status 7", self.command("reproduce").stderr)

    def test_missing_and_changed_input(self):
        self.study()
        raw = write(self.root / "data/raw/input.txt", "b")
        self.assertIn("Checksum mismatch", self.command("check").stdout)
        raw.rename(raw.with_suffix(".old"))
        self.assertIn("Missing input", self.command("reproduce").stdout)

    def test_fingerprints_and_private_errors(self):
        self.study()
        name = "data/raw/input.txt"
        self.assertIn(self.plan["inputs"][name]["sha256"], self.command("check", "--fingerprint", name).stdout)
        write(self.root / "analysis.txt", "print('private record')\nraise SystemExit(4)")
        failed = self.command("reproduce")
        self.assertNotIn("private record", failed.stdout + failed.stderr)
        self.assertIn("status 4", failed.stderr)

    def test_repeated_keys_and_wrong_step(self):
        self.study()
        write(self.root / "study.json", '{"steps": {}, "steps": {}}')
        self.assertIn("Repeated key", self.command("check").stderr)
        self.plan["steps"] = {"prepare": [sys.executable, "-V"], **self.plan["steps"]}
        self.plan["results"]["mean"]["step"] = "prepare"
        self.save()
        self.assertIn("prepare: missing output", self.command("reproduce").stderr)

    def test_bad_manifest(self):
        self.study()
        for bad in ("../outside", "table.csv", "data/raw/input.txt", ""):
            self.plan["files"] = [bad]
            self.save()
            self.assertNotEqual(self.command("archive").returncode, 0)
        write(self.root / "study.json", "{")
        self.assertIn("Fix study.json", self.command("check").stderr)

    def test_archive_review_and_raw_exclusion(self):
        self.study()
        write(self.root / "unrelated.txt", "private")
        package = self.root / "study.zip"
        self.assertIn("Review", self.command("archive").stdout)
        self.assertFalse(package.exists())
        args = ("archive", "--output", package)
        first = self.command(*args)
        self.assertIn("Created", first.stdout, first.stderr)
        with zipfile.ZipFile(package) as archive:
            self.assertIn("tools/workflow.py", archive.namelist())
            self.assertNotIn("data/raw/input.txt", archive.namelist())
            self.assertNotIn("unrelated.txt", archive.namelist())
        self.assertNotEqual(self.command(*args).returncode, 0)


class ExampleTest(unittest.TestCase):
    def test_simling_projects(self):
        for name in ("corpus", "experiment", "vowels"):
            root, env = project(self, "--example", name)
            preview = run(["tools/workflow.py", "preview"], env, cwd=root)
            self.assertEqual(preview.returncode, 0, preview.stderr)
            plan = json.loads(preview.stdout)
            self.assertEqual(plan["setup"], ["uv sync --locked" if name == "corpus" else "renv restore"])
            if name == "vowels":
                self.assertEqual(list(plan["steps"]), ["boundaries", "measure", "summarise"])
            done = run(["tools/workflow.py", "check"], env, cwd=root)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            again = run([NEW_PROJECT, root, "--example", name], env)
            self.assertIn("new example folder", again.stderr)

    @unittest.skipUnless(shutil.which("uv"), "requires uv")
    def test_reproduce_archived_corpus(self):
        root, env = project(self, "--example", "corpus")
        done = run(["tools/workflow.py", "archive", "--output", "corpus.zip"], env, cwd=root)
        self.assertIn("Created", done.stdout, done.stderr)
        target = root.parent / "review"
        with zipfile.ZipFile(root / "corpus.zip") as archive:
            archive.extractall(target)
        done = run(["tools/workflow.py", "reproduce"], env, cwd=target)
        self.assertIn("Matched paper", done.stdout, done.stderr)
