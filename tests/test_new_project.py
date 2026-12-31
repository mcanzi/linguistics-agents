import json
import os
import unittest

from tests.helpers import HARNESSES, NEW_PROJECT, SKILL, configure, environment, folder, git, project, run, snapshot, write

TOOL = "tools/hook.R"
HOOK = 'tools/run.R" hook'


class NewProjectTest(unittest.TestCase):
    def test_help_names_every_harness(self):
        root = folder(self)
        done = run([NEW_PROJECT, "--help"], environment(root), cwd=root)
        self.assertEqual(done.returncode, 0, done.stderr)
        for option in ("--harness", "--update", *HARNESSES):
            self.assertIn(option, done.stdout)
        self.assertFalse((root / "tools").exists())

    def test_failed_upgrade_keeps_previous_settings_and_tools(self):
        root, env = project(self)
        configure(root, skill_version="1.0.1")
        write(root / "tools/common.R", "previous")
        raw = write(root / "data/raw/sample.txt", "keep")
        mode = raw.stat().st_mode
        write(root / TOOL, "older").chmod(0o444)
        before = snapshot(root)
        done = run([NEW_PROJECT, root, "--update", "--harness", "codex", "--personal-data", "no", "--language", "python"], env)
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(raw.stat().st_mode, mode)
        self.assertFalse((root / "src").exists())
        self.assertIn(TOOL, done.stderr.replace("\\", "/"))
        self.assertEqual(snapshot(root), before)

    def test_late_setup_error_keeps_personal_data_protected(self):
        root, env = project(self)
        write(root / "CLAUDE.md", "old\x00instructions")
        before = snapshot(root)
        done = run([NEW_PROJECT, root, "--update", "--personal-data", "no"], env)
        self.assertIn("CLAUDE.md", done.stderr)
        self.assertEqual(snapshot(root), before)

    @unittest.skipIf(os.name == "nt", "creating symbolic links can require administrator rights")
    def test_an_existing_instruction_link_is_left_alone(self):
        root, env = project(self)
        link = root / "CLAUDE.md"
        link.symlink_to("AGENTS.md")
        original = link.read_bytes()
        done = run([NEW_PROJECT, root, "--update"], env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(link.is_symlink())
        self.assertEqual(link.read_bytes(), original)

    def test_failed_git_check_restores_replaced_files(self):
        root, env = project(self)
        configure(root, skill_version="1.0.1")
        write(root / "tools/common.R", "previous")
        write(root / ".git/index", "invalid index")
        before = snapshot(root)
        done = run([NEW_PROJECT, root, "--update", "--harness", "codex", "--personal-data", "no"], env)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("index", done.stderr)
        self.assertEqual(snapshot(root), before)

    def test_update_changes_language_only_when_requested(self):
        root, env = project(self)
        for args in (("--language", "python"), ()):
            done = run([NEW_PROJECT, root, "--update", *args], env)
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertTrue((root / "src").is_dir())
            self.assertEqual(json.loads((root / "tools/config.json").read_text())["language"], "python")
            self.assertTrue((root / "R").is_dir())

    def test_no_empty_destination(self):
        root = folder(self)
        done = run([NEW_PROJECT, ""], environment(root), cwd=root)
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(list(root.iterdir()), [])

    @unittest.skipIf(os.name == "nt", "creating symbolic links can require administrator rights")
    def test_setup_refuses_a_link_as_the_project_folder(self):
        base = folder(self)
        sample = write(base / "real/data/raw/new.txt", "original")
        alias = base / "alias"
        alias.symlink_to(base / "real")
        mode = sample.stat().st_mode
        done = run([NEW_PROJECT, str(alias) + "/"], environment(base))
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(sample.stat().st_mode, mode)
        self.assertFalse((base / "real/.git").exists())

    def test_hook_parent_must_be_a_directory(self):
        root, env = project(self)
        write(root / ".pi/extensions", "unrelated")
        before = snapshot(root)
        done = run([NEW_PROJECT, root, "--update", "--harness", "pi"], env)
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(snapshot(root), before)

    @unittest.skipIf(os.name == "nt", "creating symbolic links can require administrator rights")
    def test_setup_leaves_linked_targets_untouched(self):
        for name in ("data/raw", "tools", ".codex", TOOL):
            with self.subTest(name=name):
                base = folder(self)
                root = base / "study"
                sample = write(base / "external/sample.txt", "original")
                mode = sample.stat().st_mode
                link = root / name
                link.parent.mkdir(parents=True)
                link.symlink_to(sample if name == TOOL else sample.parent)
                done = run([NEW_PROJECT, root, "--update", "--harness", "codex"], environment(base))
                self.assertIn("without links", done.stderr)
                self.assertFalse((root / ".git").exists())
                self.assertEqual(sample.stat().st_mode, mode)
                self.assertEqual(snapshot(sample.parent), {"sample.txt": b"original"})

    def test_manuscript_choice_is_independent_of_analysis(self):
        for choice, extension in (("word", ".docx"), ("quarto", ".qmd"), ("latex", ".tex"), ("markdown", ".md")):
            with self.subTest(choice=choice):
                root, env = project(self, "--language", "python", "--manuscript", choice)
                readme = root / "README.md"
                original = readme.read_text()
                self.assertIn(extension, next(line for line in original.splitlines() if "`paper/`" in line))
                self.assertTrue((root / "src").is_dir())
                self.assertFalse(any((root / "paper").iterdir()))
                done = run([NEW_PROJECT, root, "--update"], env)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(readme.read_text(), original)

    def test_word_guidance_with_existing_manuscript(self):
        base = folder(self)
        root = base / "study"
        readme = write(root / "README.md", "Study notes")
        paper = write(root / "paper/draft.docx", "Existing draft")
        done = run([NEW_PROJECT, root, "--manuscript", "word"], environment(base))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("inline", done.stdout)
        self.assertIn("check", done.stdout)
        self.assertIn("manually", done.stdout)
        self.assertEqual(readme.read_text(), "Study notes")
        self.assertEqual(paper.read_text(), "Existing draft")

    def test_unrelated_tool_is_never_installed_as_a_hook(self):
        base = folder(self)
        root = base / "study"
        tool = write(root / TOOL, "other project")
        for options in ([], ["--update"]):
            done = run([NEW_PROJECT, root, "--harness", "codex", *options], environment(base))
            self.assertIn(TOOL, done.stderr)
            self.assertEqual(tool.read_text(), "other project")
            self.assertFalse((root / ".codex/hooks.json").exists())

    def test_unrelated_config_does_not_make_a_project_managed(self):
        for options in ([], ["--update"]):
            with self.subTest(options=options):
                base = folder(self)
                root = base / "study"
                write(root / "tools/config.json", '{"raw":"raw"}')
                write(root / TOOL, "other project")
                data = write(root / "raw/sample.txt", "original")
                before = snapshot(root)
                mode = data.stat().st_mode
                done = run([NEW_PROJECT, root, "--harness", "codex", *options], environment(base))
                self.assertNotEqual(done.returncode, 0)
                self.assertIn("tools/config.json", done.stderr)
                self.assertEqual(snapshot(root), before)
                self.assertEqual(data.stat().st_mode, mode)
                self.assertFalse((root / ".git").exists())

    def test_hard_links_keep_the_original_data_and_permissions(self):
        for name in ("data/raw/sample", "tools/common.R"):
            base = folder(self)
            original = write(base / "original", "keep")
            mode = original.stat().st_mode
            target = base / "study" / name
            target.parent.mkdir(parents=True)
            os.link(original, target)
            done = run([NEW_PROJECT, base / "study", "--update"], environment(base))
            self.assertIn("link", done.stderr)
            self.assertEqual((original.read_text(), original.stat().st_mode), ("keep", mode))
            self.assertFalse((base / "study/.git").exists())

    def test_creates_the_project(self):
        root, _ = project(self, "--title", "Vowel formants", "--harness", "claude-code", "--harness", "codex")
        agents = (root / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("# Vowel formants", agents)
        self.assertIn("The researcher makes the analytic decisions", agents)
        self.assertNotIn("{{", agents)
        readme = (root / "README.md").read_text(encoding="utf-8")
        self.assertIn("`R/`", readme)
        self.assertIn("Quarto (`.qmd`)", readme)
        self.assertIn("and `R/` the code they share", agents)
        self.assertIn("data/raw/", (root / ".gitignore").read_text(encoding="utf-8").splitlines())
        self.assertIn("name: vowel_study", (root / "data" / "data-dict.yaml").read_text(encoding="utf-8"))
        self.assertEqual((root / "ai_usage.csv").read_text(encoding="utf-8"),
                         "date,tool,tool_version,model,skill_version,session,purpose\n")
        config = json.loads((root / "tools" / "config.json").read_text(encoding="utf-8"))
        self.assertEqual((config["raw"], config["personal_data"]), ("data/raw", True))
        self.assertTrue((root / TOOL).read_text(encoding="utf-8").startswith(
            "# From linguistics-agents "))
        for settings in (".claude/settings.json", ".codex/hooks.json"):
            hooks = json.loads((root / settings).read_text(encoding="utf-8"))["hooks"]
            self.assertEqual(sorted(hooks), ["PreToolUse", "SessionStart", "Stop"])
        self.assertFalse((root / ".posit").exists())
        for name in ("analysis", "data/raw", "output", "figures", "paper", "R"):
            self.assertTrue((root / name).is_dir(), name)
        self.assertTrue((root / ".git").is_dir())

    def test_python_projects_get_src_and_uv(self):
        root, _ = project(self, "--language", "python", "--personal-data", "no")
        self.assertTrue((root / "src").is_dir())
        self.assertFalse((root / "R").exists())
        self.assertIn("`uv.lock`", (root / "README.md").read_text(encoding="utf-8"))
        self.assertFalse(json.loads((root / "tools" / "config.json").read_text(encoding="utf-8"))["personal_data"])

    def test_a_second_run_changes_nothing(self):
        root, env = project(self, "--harness", "posit-assistant")
        before = snapshot(root)
        done = run([NEW_PROJECT, root, "--harness", "posit-assistant"], env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Created: nothing", done.stdout)
        self.assertIn("Updated: nothing", done.stdout)
        self.assertEqual(snapshot(root), before)

    def test_an_existing_project_keeps_its_files_and_settings(self):
        base = folder(self)
        env = environment(base)
        root = base / "study"
        write(root / "README.md", "My own README\n")
        write(root / ".claude" / "settings.json", json.dumps(
            {"model": "opus", "hooks": {"Stop": [{"hooks": [{"type": "command", "command": "echo done"}]}]}}))
        write(root / "CLAUDE.md", "Use the tidyverse.\n")
        done = run([NEW_PROJECT, root, "--harness", "claude-code"], env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Add a line with @AGENTS.md to CLAUDE.md", done.stdout)
        self.assertEqual((root / "README.md").read_text(encoding="utf-8"), "My own README\n")
        settings = json.loads((root / ".claude" / "settings.json").read_text(encoding="utf-8"))
        self.assertEqual(settings["model"], "opus")
        commands = [h["command"] for group in settings["hooks"]["Stop"] for h in group["hooks"]]
        self.assertEqual(commands[0], "echo done")
        self.assertIn(f"{HOOK} claude-code", commands[1])

    def test_broken_settings_stop_the_setup_before_anything_is_written(self):
        base = folder(self)
        root = base / "study"
        write(root / ".codex" / "hooks.json", "{")
        done = run([NEW_PROJECT, root, "--harness", "codex"], environment(base))
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("hooks.json is not valid JSON", done.stderr)
        self.assertEqual(sorted(p.name for p in root.iterdir()), [".codex"])

    def test_setup_does_not_initialise_a_project_in_a_bare_repository(self):
        root = folder(self)
        env = environment(root)
        git(root, env, "init", "--bare", "-q")
        done = run([NEW_PROJECT, root], env)
        self.assertIn("work tree", done.stderr)
        self.assertFalse((root / ".git").exists())
        self.assertFalse((root / "tools").exists())

    def test_a_folder_inside_another_repository_is_refused(self):
        base = folder(self)
        env = environment(base)
        git(base, env, "init", "-q")
        done = run([NEW_PROJECT, base / "study"], env)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("is inside the git repository", done.stderr)
        self.assertFalse((base / "study").exists())

    def test_update_refreshes_the_tools_and_nothing_else(self):
        root, env = project(self, "--harness", "codex")
        write(root / TOOL, "changed\n")
        write(root / "AGENTS.md", "Our own notes\n")
        run([NEW_PROJECT, root], env)
        self.assertEqual((root / TOOL).read_text(encoding="utf-8"), "changed\n")
        done = run([NEW_PROJECT, root, "--update"], env)
        self.assertIn(TOOL, done.stdout.split("Updated: ")[1].splitlines()[0])
        source = (SKILL / "scripts" / "hook.R").read_text(encoding="utf-8")
        self.assertTrue((root / TOOL).read_text(encoding="utf-8").endswith(source))
        self.assertEqual((root / "AGENTS.md").read_text(encoding="utf-8"), "Our own notes\n")

    def test_raw_data_become_read_only(self):
        root, env = project(self)
        raw = write(root / "data" / "raw" / "speaker_01.TextGrid", "File type = \"ooTextFile\"\n")
        run([NEW_PROJECT, root], env)
        self.assertFalse(os.access(raw, os.W_OK))

    def test_without_git_gives_a_plain_error(self):
        base = folder(self)
        done = run([NEW_PROJECT, base / "study"], dict(environment(base), PATH=str(base)))
        self.assertEqual(done.returncode, 1)
        self.assertIn("git is not installed", done.stderr)
        self.assertNotIn("Traceback", done.stderr)


class SettingsTest(unittest.TestCase):
    def test_title_with_yaml_and_template_syntax(self):
        title = 'Vowels: "A" # {{name}}'
        root, _ = project(self, "--title", title)
        dictionary = (root / "data/data-dict.yaml").read_text(encoding="utf-8")
        self.assertIn("label: " + json.dumps(title), dictionary)
        self.assertTrue((root / "README.md").read_text().startswith("# " + title))

    def codex_settings(self):
        root, env = project(self, "--harness", "codex")
        path = root / ".codex/hooks.json"
        config = json.loads(path.read_text())
        return root, env, path, config

    def test_unrelated_hooks_stay_in_their_group(self):
        root, env, path, config = self.codex_settings()
        extra = {"type": "command", "command": "echo " + config["hooks"]["Stop"][0]["hooks"][0]["command"]}
        config["hooks"]["Stop"][0]["hooks"].append(extra)
        write(path, json.dumps(config))
        run([NEW_PROJECT, root, "--update"], env)
        groups = json.loads(path.read_text())["hooks"]["Stop"]
        self.assertIn(extra, [handler for group in groups for handler in group["hooks"]])

    def test_update_leaves_unselected_settings_alone(self):
        root, env = project(self)
        handler = {"type": "command", "command": 'Rscript --vanilla "$HOME/other/tools/run.R" hook codex'}
        original = json.dumps({"hooks": {"Stop": [{"hooks": [handler]}]}})
        path = write(root / ".codex/hooks.json", original)
        done = run([NEW_PROJECT, root, "--update"], env)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(path.read_text(), original)

    def test_update_replaces_only_the_previous_hook(self):
        root, env, path, config = self.codex_settings()
        hooks = config["hooks"]["Stop"][0]["hooks"]
        other = {"type": "command", "command": "echo tools/hook.py codex"}
        hooks.append(other)
        python = '"$(git rev-parse --show-toplevel)/tools/hook.py" codex'
        current = "/usr/local/bin/" + hooks[0]["command"]
        for previous in (f"python3 {python}", f"py -3 {python}", current, current):
            hooks[0]["command"] = previous
            write(path, json.dumps(config))
            if previous == current:
                self.assertIn("codex configured", run([root / "tools/workflow", "doctor"], env, cwd=root).stdout)
            done = run([NEW_PROJECT, root, "--update"], env)
            self.assertEqual(done.returncode, 0, done.stderr)
            groups = json.loads(path.read_text())["hooks"]["Stop"]
            handlers = [handler for group in groups for handler in group["hooks"]]
            self.assertEqual(len(handlers), 2)
            self.assertIn(other, handlers)
            self.assertIn(f"{HOOK} codex", handlers[-1]["command"])

    def test_invalid_hook_list_leaves_project_unchanged(self):
        root, env = project(self, "--harness", "codex")
        write(root / ".codex/hooks.json", '{"hooks":{"Stop":[null]}}')
        before = snapshot(root)
        done = run([NEW_PROJECT, root, "--update"], env)
        self.assertIn("hooks.json", done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        self.assertEqual(snapshot(root), before)


if __name__ == "__main__":
    unittest.main()
