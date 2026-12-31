import hashlib
import json
import os
import re
import shutil
import sys
import zipfile
import unittest

from tests.helpers import HARNESSES, NEW_PROJECT, SKILL, configure, git, hook, project, run, snapshot, write

AUTHOR = dict(GIT_AUTHOR_NAME="Ada Quill", GIT_AUTHOR_EMAIL="ada@example.org", GIT_COMMITTER_NAME="Ada Quill",
              GIT_COMMITTER_EMAIL="ada@example.org")


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        self.root, self.env = project(self, "--harness", "codex")

    def command(self, *args):
        return run(["tools/workflow", *args], self.env, cwd=self.root)

    @unittest.skipIf(os.name == "nt", "creating symbolic links can require administrator rights")
    def test_linked_project_records_are_not_read_or_updated(self):
        for name, command in (("tools/config.json", "preview"), ("ai_usage.csv", "check")):
            path = self.root / name
            original = self.root.parent / path.name
            path.rename(original)
            path.symlink_to(original)
            before = original.read_bytes()
            if command == "check":
                event = {"session_id": "sample", "hook_event_name": "SessionStart"}
                self.assertIn("link", hook(self.root, self.env, "codex", event).stderr)
                self.assertEqual(original.read_bytes(), before)
            self.assertIn("link", self.command(command).stderr)
            original.replace(path)

    def test_raw_folder_cannot_include_managed_files(self):
        for name in (".git", "tools", "data", ".codex", ".pi/extensions"):
            configure(self.root, raw=name)
            done = self.command("doctor")
            self.assertIn("raw folder", done.stderr)

    def test_pi_needs_current_project_tools(self):
        configure(self.root, skill_version="1.0.1")
        before = snapshot(self.root)
        attempt = run([NEW_PROJECT, self.root, "--harness", "pi"], self.env)
        self.assertNotEqual(attempt.returncode, 0)
        self.assertIn("--update", attempt.stderr)
        self.assertEqual(snapshot(self.root), before)

    def test_adding_pi_preserves_existing_hooks_and_requires_a_new_session(self):
        codex = self.root / ".codex/hooks.json"
        original = codex.read_bytes()
        done = run([NEW_PROJECT, self.root, "--update", "--harness", "pi"], self.env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(codex.read_bytes(), original)
        report = self.command("doctor")
        self.assertEqual(report.returncode, 0, report.stderr)
        self.assertIn("pi configured. No session ID logged yet.", report.stdout)
        for command in ("rm -r .pi", "mv .pi/extensions backup", "mv -n .pi/extensions/linguistics-agents.js data/raw/"):
            event = dict(hook_event_name="PreToolUse", tool_name="bash", tool_input=dict(command=command))
            self.assertEqual(hook(self.root, self.env, "pi", event).returncode, 2)
        extension = write(self.root / ".pi/extensions/linguistics-agents.js", "custom")
        self.rejected("doctor", extension.name)
        update = run([NEW_PROJECT, self.root, "--update"], self.env)
        self.assertNotEqual(update.returncode, 0)
        self.assertEqual(extension.read_text(), "custom")

    @unittest.skipIf(os.name == "nt", "creating symbolic links can require administrator rights")
    def test_update_leaves_an_unrequested_pi_folder_alone(self):
        (self.root / ".pi").symlink_to(self.root.parent)
        done = run([NEW_PROJECT, self.root, "--update"], self.env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue((self.root / ".pi").is_symlink())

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
        for harness in HARNESSES:
            root, env = project(self, "--harness", harness, "--example", "agreement")
            state = "requested" if harness == "hermes" else "configured"
            self.assertIn(f"{harness} {state}", run(["tools/workflow", "doctor"], env, cwd=root).stdout)
            event = {"session_id": "sample", "hook_event_name": "SessionStart"}
            self.assertIn("sample", hook(root, env, harness, event).stdout)
            status = run(["tools/workflow", "doctor"], env, cwd=root)
            self.assertIn("Last logged session", status.stdout)
            self.assertIn("without a purpose", run(["tools/workflow", "check"], env, cwd=root).stdout)
            run(["tools/ai_log", "purpose", "evaluate labels", "--session", "sample"], env, cwd=root)
            event["hook_event_name"] = "Stop"
            self.assertEqual(hook(root, env, harness, event).returncode, 0)
            self.assertEqual(run(["tools/workflow", "check"], env, cwd=root).returncode, 0)

    def test_doctor_checks_the_files_declared_for_reproduction(self):
        root, env = project(self, "--example", "agreement")
        path = root / "study.json"
        plan = json.loads(path.read_text())
        plan["files"].remove("renv.lock")
        write(path, json.dumps(plan))
        done = run(["tools/workflow", "doctor"], env, cwd=root)
        self.assertIn("renv.lock", done.stdout)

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

    @unittest.skipUnless(shutil.which("uv"), "requires uv")
    def test_sync_uses_only_the_copied_project(self):
        self.study()
        write(self.root / "pyproject.toml", '[project]\nname = "study"\nversion = "1"\nrequires-python = ">=3.9"\n')
        write(self.root / "uv.lock", 'version = 1\nrevision = 5\nrequires-python = ">=3.9"\n\n'
              '[[package]]\nname = "study"\nversion = "1"\nsource = { virtual = "." }\n')
        (self.root / "analysis.txt").rename(self.root / "analysis.py")
        self.plan["files"] = ["analysis.py", "pyproject.toml"]
        self.plan["steps"]["calculate"] = ["python", "analysis.py"]
        self.save()
        self.assertIn("uv.lock", self.command("doctor").stdout)
        self.plan["files"].append("uv.lock")
        self.save()
        self.assertEqual(json.loads(self.command("preview").stdout)["setup"], ["uv sync --locked"])
        other = self.root.parent / "other"
        manifest = write(other / "pyproject.toml", "unrelated project")
        for variable in ("UV_PROJECT", "UV_WORKING_DIR"):
            with self.subTest(variable=variable):
                done = run(["tools/workflow", "reproduce"], dict(self.env, **{variable: str(other)}), cwd=self.root)
                self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
                self.assertIn("Matched mean", done.stdout)
                self.assertEqual(list(other.iterdir()), [manifest])
                self.assertEqual(manifest.read_text(), "unrelated project")

    def assertEmailBlocked(self):
        done = self.command("archive", "--output", "study.zip")
        self.assertIn("email", done.stdout)
        self.assertFalse((self.root / "study.zip").exists())

    def test_ignored_study_files_receive_privacy_checks(self):
        self.study()
        write(self.root / "table.csv", "email\nexample@example.org\n")
        with (self.root / ".gitignore").open("a") as ignore:
            ignore.write("table.csv\n")
        self.rejected("check", "email")
        self.assertEmailBlocked()
        configure(self.root, reviewed=["table.csv"])
        self.assertEqual(self.command("check").returncode, 0)

    def rejected(self, command, problem):
        done = self.command(command)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn(problem, done.stdout + done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        return done

    def test_result_belongs_to_its_declared_step(self):
        self.study()
        self.plan["steps"]["render"] = [sys.executable, "render.txt"]
        self.plan["files"].append("render.txt")
        self.save()
        for first, last, problem in (("9", "1", "calculate"), ("1", "9", "table.csv")):
            for name, value in (("analysis", first), ("render", last)):
                write(self.root / f"{name}.txt", f"open('table.csv', 'w').write('estimate\\n{value}\\n')")
            done = self.rejected("reproduce", problem)
            self.assertNotIn("Matched mean", done.stdout)
        self.plan["results"]["mean"]["step"] = "render"
        self.save()
        write(self.root / "render.txt", "pass")
        self.assertIn("before render", self.command("reproduce").stderr)

    @unittest.skipIf(os.name == "nt", "renv locks package link directories on Unix")
    def test_locked_sandbox_cleanup_preserves_package_permissions(self):
        self.study()
        package = self.root / "library"
        package.mkdir()
        package.chmod(0o755)
        script = self.root / "analysis.txt"
        setup = (script.read_text() + "\nfolder = pathlib.Path('renv/sandbox/R/library')\n"
                 "folder.mkdir(parents=True)\n"
                 f"(folder / 'package').symlink_to({str(package)!r})\n"
                 "folder.chmod(0o555)\n")
        for code, expected in ((0, 0), (7, 1)):
            write(script, setup + f"raise SystemExit({code})\n")
            done = self.command("reproduce")
            self.assertEqual(package.stat().st_mode & 0o777, 0o755)
            self.assertEqual(done.returncode, expected, done.stderr)
            if code:
                self.assertIn("status 7", done.stderr)

    def test_registration_matches_plan_and_decisions(self):
        self.study()
        name = "preregistration.csv"
        self.plan["hypotheses"] = ["H1", "H2"]
        self.save()
        self.rejected("preview", name)
        self.plan["files"].append(name)
        self.save()
        header = (SKILL / "assets" / name).read_text().strip() + "\n"
        first = "H1,simulation,2026-01-01,longer,duration,analysis.txt,mean,none,\n"
        second = "H2,simulation,2026-01-01,lower,pitch,analysis.txt,,No pitch data,2026-02-01\n"
        path = self.root / name
        for rows, problem in (("", "H1"), (first, "H2"), (first * 2, "Repeated"),
                              (first.replace("mean", "other"), "other"), (second, "decisions.md"),
                              (first.replace("none", ""), "deviation"), (first.replace("mean", ""), "result_id"),
                              (first + "short\n", "columns"), (first.replace("01-01", "02-30"), "dates"),
                              (second.replace("2026-02", "2025-02"), "before registration")):
            write(path, header + rows)
            self.rejected("check", problem)
        write(path, header + first + second)
        write(self.root / "decisions.md", "| 2026-02-01 | H20 | No pitch data |\n")
        self.rejected("archive", "decisions.md")
        write(self.root / "decisions.md", "| 2026-02-01 | H2 | No pitch data |\n")
        self.assertEqual(self.command("check").returncode, 0)
        self.plan["hypotheses"] = ["H1"]
        self.save()
        self.rejected("check", "H2")
        for invalid in (["H2", "H2"], [], [None], "H1"):
            self.plan["hypotheses"] = invalid
            self.save()
            self.rejected("preview", "hypotheses")

    def study_with_claim(self, key, where, text):
        self.study()
        self.plan["results"]["paper"] = dict(path="paper.md", step="calculate")
        claim = dict(result="mean", paper="paper", where=where, text=text)
        self.plan["claims"] = {key: claim}
        self.save()
        return claim

    def failing_claims(self, cases):
        """The cases whose claim fails when each case has its own table, manuscript and claim in one study."""
        self.study()
        self.plan["claims"] = {}
        for index, (value, paper, text) in enumerate(cases):
            for kind, ending, content in (("result", "csv", f'n\n"{value}"\n'), ("paper", "md", paper)):
                name = f"{kind}{index}.{ending}"
                write(self.root / name, content)
                self.plan["results"][f"{kind}{index}"] = dict(path=name, step="calculate")
            self.plan["claims"][str(index)] = dict(result=f"result{index}", paper=f"paper{index}", where={}, text=text)
        self.save()
        done = self.command("check")
        self.assertEqual(done.stderr, "")
        return [cases[int(index)] for index in re.findall(r"Claim (\d+):", done.stdout)]

    def test_claims_match_whole_numbers(self):
        spaces = " ", "\u00a0", "\u202f", "\u2009"
        wrong = [("50", f"N = 50{mark}000", "N = {n}") for mark in (*spaces, ",", "'", "\u2019", "\\,")]
        wrong += [("500", f"We kept 1{mark}500 items.", "{n} items") for mark in (*spaces, ",", "'", "\u2019", "\\,")]
        wrong += [("50", f"N = 50{mark}%", "N = {n}") for mark in ("", "\\", *spaces)]
        wrong += [("50", paper, "N = {n}") for paper in ("N = 50.5", "N = 50. N = 50.", "N = 50\u00b5s", "\u00e9N = 50", "No result")]
        wrong += [("50", "We counted 50 tokens of a\u0303.", "{n} tokens of a"), ("50", "N = 50\n000 words", "N = {n}")]
        right = [("50", f"N{mark}={mark}50{mark}participants", "N = {n}") for mark in spaces]
        right += [("50", paper, "N = {n}") for paper in ("N = 50.", "N = 50 2020", "N = 50 12", "N = 50, 120 words")]
        right += [("5000", "N = 5000 120", "N = {n}"), ("500", "In 2020 500 items", "{n} items"),
                  ("5", "We excluded 5 trials. 120 remained.", "excluded {n} trials."),
                  ("120", "## Experiment 1\n\n120 people took part.", "{n} people"),
                  ("50", "N = 50\n \n120 words were rated.", "N = {n}"),
                  ("50", "## Results\n\n\nN = 50\nwords", "Results N = {n} words")]
        self.assertEqual(self.failing_claims(wrong + right), wrong)

    def test_claims_reject_shifted_columns(self):
        self.study_with_claim("count", {}, "N = {n}")
        write(self.root / "table.csv", "n,events\n50,5,7\n")
        write(self.root / "paper.md", "N = 5")
        self.rejected("check", "columns in table.csv")

    def test_late_extra_fields_cannot_create_a_matching_row(self):
        self.study_with_claim("count", {"events": "12"}, "N = {n}")
        write(self.root / "table.csv", "n,events\n1,2\n3,4\n5,6\n7,8\n9,10,11,12\n")
        write(self.root / "paper.md", "N = 11")
        self.rejected("check", "columns in table.csv")

    def test_literal_percent_signs_are_part_of_a_number(self):
        wrong = [("50", "N = 50" + mark, "N = {n}") for mark in (r" \%", r"\,\%", r"\,%")]
        self.assertEqual(self.failing_claims(wrong), wrong)

    def test_claims_read_plain_finite_numbers(self):
        text = "5_0", "\u0665\u0660", "\uff15\uff10", "1e999", "inf", "NaN", "0x1A", "", "1,5", "50 000", "50%", "5d1", "1e"
        numbers = "50", "+50", "-5", "5.", ".5", "5e1", " 50 ", "50\u00a0"
        cases = [(value, f"N = {value.strip()}", "N = {n}") for value in (*text, *numbers)]
        rounded = [("2.675", "2.67", ".2f"), ("0.285", "0.28", ".2f"), ("-0.001", "-0.00", ".2f"), ("5e1", "50.0", ".1f")]
        cases += [(value, f"N = {paper}", f"N = {{n:{places}}}") for value, paper, places in rounded]
        self.assertEqual(self.failing_claims(cases), cases[:len(text)])

    def test_claims_check_saved_and_rebuilt_results(self):
        claim = self.study_with_claim("stress", {"term": "stress"},
                                      "Stress was {estimate:.2f} [{low:.2f}, {high:.2f}] for {n} items.")
        table = "term,estimate,low,high,n\nstress,1.004,0.51,1.5,50\n"
        paper = "Stress was 1.00 [0.51, 1.50]\nfor 50 items."
        path = write(self.root / "table.csv", table)
        for wrong in ("11.00", "-1.00", "1.01"):
            write(self.root / "paper.md", paper.replace("1.00", wrong))
            self.rejected("check", "stress")
        write(self.root / "paper.md", paper)
        for broken in (table * 2, table.replace("stress", "duration"), table.replace("1.004", "NaN"),
                       table.replace("1.004", "private"), table.replace("low", "high")):
            write(path, broken)
            self.assertNotIn("private", self.rejected("check", "stress").stdout)
        write(path, table)
        self.assertEqual(self.command("check").returncode, 0)
        for estimate, expected in (("1.006", 1), ("1.004", 0)):
            rebuilt = table.replace("1.004", estimate)
            write(self.root / "analysis.txt", f"open('table.csv','w').write({rebuilt!r})\n"
                  f"open('paper.md','w').write({paper!r})")
            done = self.command("reproduce")
            self.assertEqual(done.returncode, expected, done.stdout + done.stderr)
        for key, bad in (("paper", "unknown"), ("text", "No numbers"), ("where", []), ("text", "{n.__class__}")):
            self.plan["claims"]["stress"] = dict(claim, **{key: bad})
            self.save()
            self.rejected("preview", "stress")

    def test_preview_from_a_trusted_copy_needs_no_data_or_project_programs(self):
        self.study()
        (self.root / "data/raw/input.txt").rename(self.root / "withheld.txt")
        self.plan["steps"]["calculate"].append("argument with spaces")
        self.save()
        write(self.root / "tools/workflow.R", "quit(status = 7)")
        before = snapshot(self.root)
        for _ in range(2):
            done = run([SKILL / "scripts/workflow", "preview", self.root], dict(self.env, PATH=""))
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
        write(self.root / "table.csv", "estimate\n5_0\n")
        write(self.root / "analysis.txt", "open('table.csv', 'w').write('estimate\\n50\\n')")
        self.assertIn("row 2, column 1", self.command("reproduce").stdout)
        write(self.root / "analysis.txt", "pass")
        self.assertIn("missing output", self.command("reproduce").stderr)
        write(self.root / "analysis.txt", "raise SystemExit(7)")
        self.assertIn("failed with status 7", self.command("reproduce").stderr)

    def test_tolerances_by_column(self):
        self.study()
        self.plan["results"]["mean"]["atol"] = {"estimate": 0.01, "Std. Error": 0.001}
        self.save()
        header = "id,n,estimate,Std. Error\n"
        write(self.root / "table.csv", header + "001,50,1,0.2\n")
        for row, column in (("001,50,1.005,0.2005", None), ("1,50,1,0.2", 1), ("001,50.0,1,0.2", 2),
                            ("001,50,1.02,0.2", 3), ("001,50,1,0.205", 4), ("001,50,NA,0.2", 3)):
            with self.subTest(row=row):
                table = header + row + "\n"
                write(self.root / "analysis.txt", f"open('table.csv', 'w').write({table!r})")
                if column:
                    self.rejected("reproduce", f"row 2, column {column}")
                else:
                    done = self.command("reproduce")
                    self.assertIn("Matched mean", done.stdout, done.stderr)

    def test_tolerance_boundaries_and_large_integers(self):
        self.study()
        for old, new, limit, match in (("1.00", "1.01", 0.01, True), ("1", "1.0100001", 0.01, False),
                                       ("0.06", "0.07", 0.01, True), ("-0.13", "-0.12", 0.01, True),
                                       ("1000000000000000.0", "1000000000000000.125", 0.07, False),
                                       ("9007199254740992", "9007199254740993", 0, False),
                                       ("1.00", "1", 0, True), ("0", "1e-20", 0, False)):
            with self.subTest(old=old, new=new, limit=limit):
                self.plan["results"]["mean"]["atol"] = {"estimate": limit}
                self.save()
                write(self.root / "table.csv", f"estimate\n{old}\n")
                write(self.root / "analysis.txt", f"open('table.csv', 'w').write('estimate\\n{new}\\n')")
                done = self.command("reproduce")
                self.assertIn("Matched mean" if match else "row 2, column 1", done.stdout, done.stderr)

    def test_inline_study_commands_require_lockfiles(self):
        self.study()
        for step, lock in ((["Rscript", "-e", "print(1)"], "renv.lock"),
                           (["Rscript", "--vanilla", "-e", "print(1)"], "renv.lock"),
                           (["python3", "-c", "print(1)"], "uv.lock"),
                           (["python3", "-Bc", "print(1)"], "uv.lock"),
                           (["python3", "-W", "ignore", "-c", "print(1)"], "uv.lock")):
            self.plan["steps"]["calculate"] = step
            self.save()
            for command in ("doctor", "check", "reproduce"):
                with self.subTest(step=step, command=command):
                    self.rejected(command, lock)

    def test_tolerance_column_can_contain_a_semicolon(self):
        self.study()
        write(self.root / "table.csv", "id,Time; seconds\nA,1\n")
        self.plan["results"]["mean"]["atol"] = {"Time; seconds": 0.01}
        self.save()
        done = self.command("check")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_tolerances_preserve_empty_rows(self):
        self.study()
        self.plan["results"]["mean"]["atol"] = {"estimate": 0.01}
        self.save()
        write(self.root / "table.csv", "estimate\n1\n\n2\n")
        write(self.root / "analysis.txt", "open('table.csv', 'w').write('estimate\\n1\\n2\\n')")
        self.rejected("reproduce", "shape changed")

    def test_invalid_tolerance_columns(self):
        self.study()
        result = self.plan["results"]["mean"]
        for limit in ({}, {"": 0}, {"estimate": -1}, {"estimate": True}, {"estimate": "1"}, [1]):
            result["atol"] = limit
            self.save()
            self.rejected("preview", "mean")
        result["atol"] = {"estimate": 0}
        self.save()
        for header in ("other,n", "estimate,estimate"):
            write(self.root / "table.csv", header + "\n1,2\n")
            self.rejected("check", "estimate")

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

    def test_archive_excludes_raw_paths_in_other_letter_case(self):
        self.study()
        if not (self.root / "DATA/RAW").exists():
            self.skipTest("this disk tells DATA from data")
        self.plan["inputs"]["DATA/RAW/INPUT.TXT"] = self.plan["inputs"].pop("data/raw/input.txt")
        self.save()
        done = self.command("archive", "--output", "study.zip")
        self.assertEqual(done.returncode, 0, done.stderr + done.stdout)
        with zipfile.ZipFile(self.root / "study.zip") as archive:
            self.assertNotIn("DATA/RAW/INPUT.TXT", archive.namelist())

    def test_archive_excludes_equivalent_unicode_raw_paths(self):
        self.study()
        raw = "data/räw"
        alternate = "data/ra\u0308w/input.txt"
        (self.root / "data/raw").rename(self.root / raw)
        configure(self.root, raw=raw)
        write(self.root / ".gitignore", f"/{raw}/\n")
        if not (self.root / alternate).exists():
            self.skipTest("this disk distinguishes the two spellings")
        self.plan["inputs"][alternate] = self.plan["inputs"].pop("data/raw/input.txt")
        self.save()
        done = self.command("archive", "--output", "study.zip")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        with zipfile.ZipFile(self.root / "study.zip") as archive:
            self.assertFalse(any(name.endswith("/input.txt") for name in archive.namelist()))

    def test_export_with_a_comma_in_one_heading_requires_review(self):
        self.study()
        write(self.root / "table.csv", "id;email;Time, seconds\n1;sample@example.invalid;10\n")
        self.assertEmailBlocked()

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
            self.assertIn("tools/workflow.R", archive.namelist())
            self.assertNotIn("data/raw/input.txt", archive.namelist())
            self.assertNotIn("unrelated.txt", archive.namelist())
        self.assertNotEqual(self.command(*args).returncode, 0)

    def test_doctor_notes_a_missing_remote(self):
        self.assertIn("No Git remote", self.command("doctor").stdout)
        git(self.root, self.env, "remote", "add", "origin", "https://example.org/quillab/study.git")
        self.assertNotIn("No Git remote", self.command("doctor").stdout)

    def test_anonymous_copy_check(self):
        self.study()
        env = dict(self.env, **AUTHOR)
        for wrong in (("archive", "--anonymous", "--output", "review.zip"), ("check", "--anonymous"),
                      ("archive", "--hide", "Quill")):
            self.assertNotEqual(run(["tools/workflow", *wrong], env, cwd=self.root).returncode, 0, wrong)
        clean = run(["tools/workflow", "archive", "--anonymous"], env, cwd=self.root)
        self.assertEqual(clean.returncode, 0, clean.stdout + clean.stderr)
        self.assertIn("archive completed", clean.stdout)
        git(self.root, env, "remote", "add", "origin", "git@example.org:quillab/study.git")
        write(self.root / "CITATION.cff", 'cff-version: 1.2.0\nauthors:\n  - given-names: "Bo"\n'
              '    family-names: "Lindqvist"\nreferences:\n  - authors:\n      - family-names: "Other"\n')
        home = self.env["HOME"]
        write(self.root / "README.md", f"# Study\n\nOther notes.\nContact ada@example.org, data in {home}/data.\n"
              "Code at quillab.\n")
        write(self.root / "decisions.md", "Use one observation per speaker, as Lindqvist proposed.")
        (self.root / "figures/quill_plot.png").write_bytes(b"\x89PNG\r\n\x1a\n\xff\x00")
        self.plan["files"].append("figures/quill_plot.png")
        self.save()
        done = run(["tools/workflow", "archive", "--anonymous", "--hide", "speaker"], env, cwd=self.root)
        self.assertEqual(done.returncode, 1, done.stderr)
        for line in ('README.md:4: "ada@example.org"', f'README.md:4: "{home}"', 'README.md:5: "quillab"',
                     'decisions.md:1: "Lindqvist"', 'decisions.md:1: "speaker"',
                     'figures/quill_plot.png: the file name has "Quill"'):
            self.assertIn(line, done.stdout)
        self.assertIn("Not text, so not searched. Check their contents and document properties by hand:\n"
                      "figures/quill_plot.png", done.stdout)
        self.assertNotIn('"Other"', done.stdout)
        self.assertNotIn("proposed", done.stdout)

    def test_anonymous_check_finds_other_spellings_and_identifiers(self):
        self.study()
        git(self.root, self.env, "remote", "add", "origin", "https://gitlab.example:8443/quillgroup/prosody/study.git")
        write(self.root / "CITATION.cff", """authors:
# Order agreed
  - family-names: O'Brien
    email: pat@example.org
    orcid: "https://orcid.org/0000-0002-1825-0097" # checked
  - family-names: "D'Imperio"
  - family-names: 'N''Diaye'
  - family-names: Müller
""")
        write(self.root / "README.md", "O'Brien\nD'Imperio\nN'Diaye\nMu\u0308ller\npat@example.org\n"
              "0000-0002-1825-0097\nquillgroup\nprosody\n")
        done = self.command("archive", "--anonymous")
        found = re.findall(r'README.md:(\d)', done.stdout)
        self.assertEqual(sorted(set(found)), list("12345678"), done.stdout + done.stderr)

    def test_anonymous_check_of_an_extracted_archive(self):
        self.study()
        self.assertEqual(self.command("archive", "--output", "study.zip").returncode, 0)
        target = self.root.parent / "review"
        with zipfile.ZipFile(self.root / "study.zip") as archive:
            archive.extractall(target)
        write(target / "data/raw/input.txt", "a")
        done = run(["tools/workflow", "archive", "--anonymous", "--hide", "Synthetic"], self.env, cwd=target)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("No Git repository here", done.stdout)
        self.assertIn('LICENSE:1: "Synthetic"', done.stdout)
        bare = run(["tools/workflow", "archive", "--anonymous"], dict(self.env, HOME="/", USERPROFILE="/"),
                   cwd=target)
        self.assertEqual(bare.returncode, 1, bare.stderr)
        self.assertIn("Nothing was searched", bare.stdout)

    def test_anonymous_check_without_a_git_identity(self):
        self.study()
        env = {key: value for key, value in self.env.items() if not key.startswith(("GIT_AUTHOR", "GIT_COMMITTER"))}
        env.update(GIT_CONFIG_COUNT="1", GIT_CONFIG_KEY_0="user.useConfigOnly", GIT_CONFIG_VALUE_0="true")
        done = run(["tools/workflow", "archive", "--anonymous", "--hide", "Synthetic"], env, cwd=self.root)
        self.assertIn("GIT_AUTHOR_IDENT not searched: fatal:", done.stdout)
        self.assertNotIn("the Git name and email", done.stdout)
        self.assertIn('LICENSE:1: "Synthetic"', done.stdout)


class ExampleTest(unittest.TestCase):
    r_examples = ("experiment", "vowels")

    def examples(self):
        for name in ("agreement", *self.r_examples):
            root, env = project(self, "--example", name)
            yield name, root, env

    def archive_example(self, root, env):
        done = run(["tools/workflow", "archive", "--output", "study.zip"], env, cwd=root)
        self.assertIn("Created", done.stdout, done.stderr)
        return zipfile.ZipFile(root / "study.zip")

    def test_example_layout_and_inputs(self):
        for name, root, env in self.examples():
            with self.subTest(example=name):
                plan = json.loads((root / "study.json").read_text())
                for folder in root.rglob("*"):
                    if folder.is_dir() and ".git" not in folder.relative_to(root).parts:
                        self.assertTrue(any(p.is_file() for p in folder.iterdir()), folder)
                for path in plan["inputs"]:
                    self.assertEqual((root / path).parent, root / "data/raw")
                    self.assertFalse((root / path).stat().st_mode & 0o222)
                    self.assertEqual(git(root, env, "check-ignore", path).strip(), path)
                results = {result["path"] for result in plan["results"].values()}
                self.assertTrue(any(path.startswith("figures/") for path in results))
                self.assertIn("paper/paper.md", results)
                with self.archive_example(root, env) as archive:
                    for path in plan["inputs"]:
                        self.assertEqual(archive.read(path), (root / path).read_bytes())

    def test_simling_projects(self):
        for name, root, env in self.examples():
            preview = run(["tools/workflow", "preview"], env, cwd=root)
            self.assertEqual(preview.returncode, 0, preview.stderr)
            plan = json.loads(preview.stdout)
            self.assertEqual(plan["setup"], ["renv restore"])
            if name == "vowels":
                self.assertEqual(list(plan["steps"]), ["boundaries", "measure", "summarise"])
            original = json.loads((root / "study.json").read_text())
            self.assertEqual(plan.get("claims"), original.get("claims"))
            done = run(["tools/workflow", "check"], env, cwd=root)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
            again = run([NEW_PROJECT, root, "--example", name], env)
            self.assertIn("new example folder", again.stderr)

    def test_agreement_update_keeps_only_the_folders_in_use(self):
        root, env = project(self, "--example", "agreement")
        done = run([NEW_PROJECT, root, "--update"], env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertFalse((root / "R").exists())
        self.assertFalse((root / "src").exists())

    def test_agreement_outputs_match_on_each_platform(self):
        root, env = project(self, "--example", "agreement")
        plan = json.loads((root / "study.json").read_text())
        paths = [root / item["path"] for item in plan["results"].values()]
        expected = {path: path.read_bytes() for path in paths}
        for path in paths:
            path.unlink()
        for _ in range(2):
            done = run([root / "analysis/01_agreement.R"], env, cwd=root)
            self.assertEqual(done.returncode, 0, done.stderr)
            for path in paths:
                self.assertEqual(path.read_bytes(), expected[path], path.name)

    def test_example_archive_excludes_other_raw_data(self):
        root, env = project(self, "--example", "agreement")
        plan = json.loads((root / "study.json").read_text())
        name, info = next(iter(plan["inputs"].items()))
        other = "data/raw/other.csv"
        (root / name).rename(root / other)
        write(root / name, "replacement")
        plan["inputs"][other] = info
        plan["inputs"][name] = dict(info, sha256=hashlib.sha256(b"replacement").hexdigest())
        write(root / "study.json", json.dumps(plan))
        with self.archive_example(root, env) as archive:
            self.assertTrue(set(plan["inputs"]).isdisjoint(archive.namelist()))

    def test_private_example_excludes_raw_data(self):
        root, env = project(self, "--example", "agreement")
        configure(root, personal_data=True)
        with self.archive_example(root, env) as archive:
            self.assertFalse(any(name.startswith("data/raw/") for name in archive.namelist()))

    def test_anonymous_check_of_the_agreement_example(self):
        root, env = project(self, "--example", "agreement")
        done = run(["tools/workflow", "archive", "--anonymous", "--hide", "Canzi"], dict(env, **AUTHOR), cwd=root)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn('LICENSE:3: "Canzi"', done.stdout)
        self.assertIn('README.md:3: "Canzi"', done.stdout)

    def reproduce_archive(self, name):
        root, env = project(self, "--example", name)
        target = root.parent / "review"
        with self.archive_example(root, env) as archive:
            archive.extractall(target)
        done = run(["tools/workflow", "reproduce"], env, cwd=target)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("Matched paper", done.stdout, done.stderr)

    requires_r = unittest.skipUnless(os.environ.get("TEST_R_EXAMPLES") == "1", "set TEST_R_EXAMPLES=1")

    @requires_r
    def test_reproduce_archived_agreement(self):
        self.reproduce_archive("agreement")

    @requires_r
    def test_restore_keeps_other_projects_untouched(self):
        root, env = project(self, "--example", "experiment")
        other = root.parent / "other"
        lock = write(other / "renv.lock", "unrelated lockfile")
        env.update(RENV_PATHS_LOCKFILE=str(lock), RENV_PATHS_LIBRARY=str(other / "library"),
                   RENV_PATHS_RENV=str(other / "renv"), RENV_PATHS_LIBRARY_ROOT=str(other),
                   RENV_PROFILE="other")
        done = run(["tools/workflow", "reproduce"], env, cwd=root)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("Matched paper", done.stdout)
        self.assertEqual(list(other.iterdir()), [lock])
        self.assertEqual(lock.read_text(), "unrelated lockfile")

    @requires_r
    def test_r_version_mismatch(self):
        root, env = project(self, "--example", "experiment")
        lock = root / "renv.lock"
        data = json.loads(lock.read_text())
        data["R"]["Version"] = "4.0.0"
        write(lock, json.dumps(data))
        before = snapshot(root)
        env.update(CI="", PYTHONDONTWRITEBYTECODE="1")
        command = ["tools/workflow", "reproduce"]
        done = run(command, env, cwd=root)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("Warning", done.stderr)
        self.assertIn("4.0.0", done.stderr)
        self.assertIn("Matched paper", done.stdout)
        self.assertEqual(snapshot(root), before)
        for ci, inputs in (("true", None), ("", {})):
            if inputs is not None:
                configure(root, example_inputs=inputs)
            done = run(command, dict(env, CI=ci), cwd=root)
            self.assertNotEqual(done.returncode, 0)
            self.assertIn("4.0.0", done.stderr)
            self.assertNotIn("Running model", done.stdout)

    @requires_r
    def test_reproduce_archived_r_examples(self):
        for name in self.r_examples:
            with self.subTest(example=name):
                self.reproduce_archive(name)
