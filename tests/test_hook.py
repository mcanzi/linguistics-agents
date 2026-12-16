import csv
import json
import os
import unittest

from tests.helpers import configure, git, hook, project, run, write

CLEAN = "speaker,vowel,f1_hz\nS01,i,310\n"
DICTIONARY = """$version: 0.1.0
name: vowel_study
tables:
  - name: formants
    columns:
      - name: speaker
        type: string
        examples: [S01]
      - name: vowel
        type: string
        examples: [i]
      - name: f1_hz
        type: number
        examples: [310]
"""


def rows(root):
    with (root / "ai_usage.csv").open(encoding="utf-8", newline="") as table:
        return list(csv.DictReader(table))


def tool_call(tool, **given):
    return {"hook_event_name": "PreToolUse", "session_id": "s1", "tool_name": tool, "tool_input": given}


def shell(command):
    return tool_call("Bash", command=command)


class SessionStartTest(unittest.TestCase):
    def test_logs_the_session_once_and_tells_the_agent_its_id(self):
        root, env = project(self, "--harness", "claude-code")
        event = {"hook_event_name": "SessionStart", "session_id": "s1", "model": "claude-opus-5-5"}
        for _ in range(2):
            done = hook(root, env, "claude-code", event)
            self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("--session s1", done.stdout)
        self.assertIn("hold personal data", done.stdout)
        [row] = rows(root)
        self.assertEqual((row["tool"], row["model"], row["session"], row["purpose"]),
                         ("Claude Code", "claude-opus-5-5", "s1", ""))
        self.assertTrue(row["skill_version"])

    def test_makes_new_raw_files_read_only(self):
        root, env = project(self)
        raw = write(root / "data" / "raw" / "new.wav", "RIFF")
        hook(root, env, "codex", {"hook_event_name": "SessionStart", "session_id": "s2"})
        self.assertFalse(os.access(raw, os.W_OK))


class HookCase(unittest.TestCase):
    def setUp(self):
        self.root, self.env = project(self)

    def assertRefused(self, harness, event, refused=True):
        """Runs the hook on a tool call, checks that it was refused or allowed, and returns the reason given."""
        done = hook(self.root, self.env, harness, event)
        self.assertEqual(done.returncode, 2 if refused else 0, (event, done.stderr))
        return done.stderr


class RawDataTest(HookCase):
    def setUp(self):
        super().setUp()
        self.raw = write(self.root / "data" / "raw" / "speakers.csv", "name,email\n")

    @unittest.skipIf(os.name == "nt", "creating symbolic links can require administrator rights")
    def test_link_to_raw_data_uses_the_same_permissions(self):
        alias = self.root / "sample.csv"
        alias.symlink_to(self.raw)
        self.assertRefused("codex", tool_call("Read", file_path=str(alias)))
        self.assertRefused("claude-code", shell("head sample.csv"))
        configure(self.root, personal_data=False)
        self.assertRefused("codex", tool_call("Write", path="sample.csv"))

    def test_changes_to_raw_data_are_refused(self):
        self.assertIn("never changed", self.assertRefused("claude-code", tool_call("Edit", file_path=str(self.raw))))
        self.assertRefused("claude-code", tool_call("Write", file_path=str(self.root / "data" / "raw" / "x.csv")))
        patch = "*** Begin Patch\n*** Update File: data/raw/speakers.csv\n@@\n-name\n+id\n*** End Patch\n"
        self.assertRefused("codex", tool_call("apply_patch", command=patch))
        self.assertRefused("claude-code", tool_call("Write", file_path=str(self.root / "data" / "clean.csv")), False)
        patch = "*** Begin Patch\n*** Add File: analysis/01.R\n+read.csv('data/raw/speakers.csv')\n*** End Patch\n"
        self.assertRefused("codex", tool_call("apply_patch", command=patch), False)

    def test_personal_raw_data_are_not_opened(self):
        self.assertIn("personal data", self.assertRefused("claude-code", tool_call("Read", file_path=str(self.raw))))
        self.assertRefused("posit-assistant", tool_call("read", path="data/raw/speakers.csv"))
        self.assertRefused("posit-assistant", tool_call("bash", command="head -3 data/raw/speakers.csv"))
        self.assertRefused("codex", tool_call("Bash", command=["bash", "-lc", "ls ./data/raw"]))
        self.assertRefused("claude-code", shell(f"cat {self.raw}"))
        self.assertRefused("claude-code", shell("Rscript -e 'summary(read.csv(\"data/raw/speakers.csv\"))'"))
        self.assertRefused("claude-code", shell("Rscript analysis/01_preprocessing.R"), False)
        self.assertRefused("claude-code", tool_call("Read", file_path=str(self.root / "README.md")), False)

    def test_raw_data_without_personal_data_can_be_read_but_not_changed(self):
        configure(self.root, personal_data=False)
        self.assertRefused("claude-code", tool_call("Read", file_path=str(self.raw)), False)
        self.assertRefused("claude-code", shell("head data/raw/speakers.csv"), False)
        self.assertRefused("claude-code", shell("cp ~/Downloads/corpus.zip data/raw/"), False)
        for command in ("rm data/raw/speakers.csv", "mv data/raw/speakers.csv data/", "sed -i '' 's/a/b/' "
                        "data/raw/speakers.csv", "echo x > data/raw/speakers.csv", "git rm data/raw/speakers.csv",
                        "cd data && rm raw/speakers.csv"):
            self.assertRefused("claude-code", shell(command))

    def test_import_only_new_files(self):
        write(self.root / "export.csv", "id\n")
        write(self.root / "speakers.csv", "id\n")
        for personal in (True, False):
            configure(self.root, personal_data=personal)
            for destination in ("data/raw/", "data/raw/new.csv"):
                self.assertRefused("codex", shell(f"mv -n export.csv {destination}"), False)
            for command in ("mv export.csv data/raw/", "mv -n speakers.csv data/raw/",
                            "mv -n export.csv data/raw/speakers.csv", "mv -n tools/config.json data/raw/",
                            "mv -n data/raw/speakers.csv data/raw/new.csv", "mv -n *.csv data/raw/"):
                self.assertRefused("codex", shell(command))

    def test_fingerprint_only_with_project_workflow(self):
        command = "python3 tools/workflow.py check --fingerprint data/raw/speakers.csv"
        for suffix in ("", " 2>&1 | tail -5"):
            self.assertRefused("claude-code", shell(command + suffix), False)
        for unsafe in (command.replace("tools/", ""), command.replace("check", "archive"),
                       command + " > data/raw/new.csv", command + " && cat data/raw/speakers.csv",
                       command.replace("speakers.csv", "*.csv")):
            self.assertRefused("claude-code", shell(unsafe))

    def test_native_paths_in_shell_commands(self):
        relative = self.raw.relative_to(self.root)
        self.assertRefused("claude-code", shell(f"cat {relative}"))
        self.assertRefused("codex", shell(f'cat "{self.raw.parent / "speaker list.csv"}"'))
        self.assertRefused("claude-code", shell(f"cat {relative.name}"), False)


class ToolsTest(HookCase):
    def test_changes_to_tools_are_refused(self):
        config = str(self.root / "tools" / "config.json")
        reason = self.assertRefused("claude-code", tool_call("Edit", file_path=config))
        self.assertIn("they edit tools/config.json themselves", reason)
        self.assertRefused("posit-assistant", tool_call("edit", path="tools/hook.py"))
        patch = "*** Begin Patch\n*** Update File: tools/config.json\n@@\n-true\n+false\n*** End Patch\n"
        self.assertRefused("codex", tool_call("apply_patch", command=patch))
        for command in ("sed -i '' 's/true/false/' tools/config.json", "echo '{}' > tools/config.json",
                        "rm tools/hook.py", "cd tools && mv config.json old.json"):
            self.assertRefused("claude-code", shell(command))

    def test_tools_still_run(self):
        for command in ("python3 tools/check_project.py --all > output/check.txt",
                        "python3 tools/ai_log.py disclosure", "cat tools/config.json"):
            self.assertRefused("claude-code", shell(command), False)
        self.assertRefused("claude-code", tool_call("Read", file_path=str(self.root / "tools" / "config.json")), False)


class GitTest(HookCase):

    def test_commands_that_discard_or_rewrite_work_are_refused(self):
        for command in ("git push --force origin main", "git push -f", "git push origin +main",
                        "git push origin :old", "git reset --hard HEAD~1", "git clean -fdx", "git rebase main",
                        "git commit --amend -m x", "git checkout -- analysis/01.R", "git checkout .",
                        "git restore analysis/01.R", "git branch -D old", "git stash drop",
                        "cd analysis && git reset --hard", "git -C ../other reset --hard",
                        "GIT_EDITOR=true git rebase -i HEAD~2"):
            self.assertIn("they run it themselves", self.assertRefused("claude-code", shell(command)))

    def test_ordinary_git_commands_run(self):
        for command in ("git status", "git push origin main", "git restore --staged analysis/01.R",
                        "git log --oneline", "git diff", "git branch -d merged", "git commit -m 'drop reset --hard'"):
            self.assertRefused("claude-code", shell(command), False)

    def test_codex_commands_given_as_words(self):
        self.assertRefused("codex", tool_call("Bash", command=["git", "reset", "--hard"]))


class CommitTest(HookCase):
    def setUp(self):
        super().setUp()
        self.stage("data/data-dict.yaml", DICTIONARY)

    def commit(self, command="git commit -m 'Add the formant data'"):
        return hook(self.root, self.env, "claude-code", shell(command))

    def stage(self, name, text):
        write(self.root / name, text)
        git(self.root, self.env, "add", "-f", name)

    def test_literal_messages_still_check_the_index(self):
        messages = ('git commit -q -m "Import" -m "Keep data/raw/ private" -m "n < 10"',
                    'git commit --message="Document data/raw/"',
                    "git commit -q -F - <<'EOF'\nKeep the researcher's data/raw/ private\nEOF\n")
        for command in messages:
            self.assertEqual(self.commit(command).returncode, 0, command)
        combined = "git add README.md && git status --short && " + messages[-1]
        self.assertIn("separate command", self.commit(combined).stderr)
        for command in ('git commit -m "$(cat data/raw/x)"', 'git commit -m ok -- data/raw/x',
                        'git commit -m data/raw/*', 'git commit -m "data/raw/" --amend',
                        'git commit -F data/raw/x', messages[-1] + "cat data/raw/x",
                        "git commit -F - <<EOF\n$(cat data/raw/x)\nEOF"):
            self.assertEqual(self.commit(command).returncode, 2, command)
        self.stage("data/raw/x", "id\n")
        for command in messages:
            self.assertIn("is raw data", self.assertRefused("claude-code", shell(command)))

    def test_failed_table_inspection_blocks_the_commit(self):
        self.stage("table.csv", '"unfinished')
        self.assertIn("header", self.assertRefused("claude-code", shell("git commit -m study")))

    def test_a_clean_commit_runs(self):
        self.stage("data/formants.csv", CLEAN)
        done = self.commit()
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_raw_data_stop_the_commit(self):
        self.stage("data/raw/speakers.csv", "name\n")
        done = self.commit()
        self.assertEqual(done.returncode, 2)
        self.assertIn("data/raw/speakers.csv is raw data", done.stderr)

    def test_personal_columns_stop_the_commit_until_reviewed(self):
        self.stage("data/formants.csv", "speaker,Prolific ID,f1_hz\n")
        done = self.commit()
        self.assertEqual(done.returncode, 2)
        self.assertIn("(prolific_id)", done.stderr)
        self.stage("data/data-dict.yaml", DICTIONARY.replace("name: vowel\n", 'name: "Prolific ID"\n'))
        configure(self.root, reviewed=["data/form*.csv"])
        self.assertEqual(self.commit().returncode, 0)

    def test_recordings_stop_the_commit_when_the_data_are_personal(self):
        self.stage("figures/example.wav", "RIFF")
        self.assertIn("is a recording", self.commit().stderr)
        configure(self.root, personal_data=False)
        self.assertEqual(self.commit().returncode, 0)

    def test_undocumented_data_stop_the_commit(self):
        self.stage("data/durations.csv", "speaker,duration_ms\n")
        self.assertIn("data/durations.csv is not described in data/data-dict.yaml", self.commit().stderr)
        self.stage("data/data-dict.yaml", DICTIONARY + "  - name: durations\n    columns:\n"
                   "      - name: speaker\n        type: string\n        examples: [S01]\n"
                   "      - name: duration_ms\n        type: number\n        examples: [210]\n")
        self.assertEqual(self.commit().returncode, 0)

    def test_large_files_stop_the_commit(self):
        configure(self.root, max_file_mb=0.00001)
        self.stage("output/table.txt", "x" * 100)
        self.assertIn("output/table.txt has", self.commit().stderr)

    def test_r_code_without_renv_lock_stops_the_commit(self):
        self.stage("analysis/01_preprocessing.qmd", "```{r}\nlibrary(dplyr)\n```\n")
        self.assertIn("no renv.lock", self.commit().stderr)
        self.stage("renv.lock", "{}")
        self.assertIn("no renv.lock", self.commit().stderr)
        self.stage("renv.lock", '{"R":{"Version":"4.6.2"},"Packages":{}}')
        self.assertEqual(self.commit().returncode, 0)

    def test_python_code_without_a_lock_stops_the_commit(self):
        self.stage("src/align.py", "print(1)\n")
        self.assertIn("uv.lock", self.commit().stderr)
        self.stage("uv.lock", "")
        self.assertIn("uv.lock", self.commit().stderr)
        self.stage("uv.lock", '[[package]]\nname = "study"\nversion = "1"')
        self.assertEqual(self.commit().returncode, 0)

    def test_sessions_without_a_purpose_stop_the_commit(self):
        hook(self.root, self.env, "claude-code", {"hook_event_name": "SessionStart", "session_id": "s9"})
        self.stage("data/formants.csv", CLEAN)
        self.assertIn("without a purpose (s9)", self.commit().stderr)
        run([self.root / "tools" / "ai_log.py", "purpose", "formant table", "--session", "s9"], self.env)
        self.assertEqual(self.commit().returncode, 0)

    def test_commit_all_checks_the_tracked_changes_it_would_add(self):
        self.stage("data/formants.csv", CLEAN)
        git(self.root, self.env, "commit", "-q", "-m", "Add the formant table")
        write(self.root / "data" / "formants.csv", "speaker,email\n")
        self.assertEqual(self.commit().returncode, 0)
        self.assertIn("(email)", self.commit("git commit -am 'Update'").stderr)

    def test_stage_and_commit_require_separate_calls(self):
        result = self.commit("git add analysis && git commit -m analysis")
        self.assertIn("separate", result.stderr)

    def test_commit_after_changing_directory(self):
        self.stage("contact.csv", "email\n")
        result = self.commit("cd analysis && git -C .. commit -m study")
        self.assertIn("(email)", result.stderr)

    def test_commits_in_other_repositories_are_not_checked(self):
        self.stage("data/raw/speakers.csv", "name\n")
        other = self.root.parent / "other"
        other.mkdir()
        git(other, self.env, "init", "-q")
        self.assertEqual(self.commit(f"git -C {other} commit -m x").returncode, 0)
        self.assertIn("is raw data", self.commit(f"git -C {self.root} commit -m x").stderr)


class StopTest(unittest.TestCase):
    def setUp(self):
        self.root, self.env = project(self)
        self.home = self.root.parent / "home"

    def stop(self, harness, session, **event):
        return hook(self.root, self.env, harness, {"hook_event_name": "Stop", "session_id": session, **event})

    def test_claude_code_versions_and_models_come_from_the_transcripts(self):
        kept = self.home / "s1.jsonl"
        write(kept, "\n".join(json.dumps(e) for e in (
            {"type": "user", "version": "2.1.347", "message": {"role": "user", "content": "hi"}},
            {"type": "assistant", "version": "2.1.347", "message": {"model": "claude-opus-5-5"}},
            {"type": "assistant", "message": {"model": "<synthetic>"}})) + "\n{unfinished")
        write(self.home / "s1" / "subagents" / "a.jsonl", json.dumps({"message": {"model": "claude-haiku-5-5"}}))
        self.stop("claude-code", "s1", transcript_path=str(kept), stop_hook_active=True)
        [row] = rows(self.root)
        self.assertEqual((row["tool_version"], row["model"]), ("2.1.347", "claude-opus-5-5; claude-haiku-5-5"))

    def test_codex_versions_and_models_come_from_the_rollout(self):
        kept = write(self.home / "rollout.jsonl", "\n".join(json.dumps(e) for e in (
            {"type": "session_meta", "payload": {"cli_version": "0.177.4", "model_provider": "openai"}},
            {"type": "turn_context", "payload": {"model": "gpt-6.3"}})))
        self.stop("codex", "s2", transcript_path=str(kept), model="gpt-6.3", stop_hook_active=True)
        [row] = rows(self.root)
        self.assertEqual((row["tool"], row["tool_version"], row["model"]), ("Codex", "0.177.4", "gpt-6.3"))

    def test_posit_assistant_versions_and_models_come_from_its_folders(self):
        messages = {"message": {"role": "assistant", "providerOptions": {"providerMetadata": {
            "anthropic": {"usage": {}}, "positai": {"modelId": "claude-sonnet-5-5", "providerId": "positai"}}}}}
        write(self.home / ".posit" / "assistant" / "workspaces" / "w1" / "s3" / "lm-messages.jsonl",
              json.dumps({"message": {"role": "user"}}) + "\n" + json.dumps(messages) + "\n")
        write(self.home / ".positron" / "extensions" / "extensions.json",
              json.dumps([{"identifier": {"id": "posit.assistant"}, "version": "1.4.0"}]))
        self.stop("posit-assistant", "s3", stop_hook_active=True)
        [row] = rows(self.root)
        self.assertEqual((row["tool_version"], row["model"]), ("1.4.0", "claude-sonnet-5-5"))

    def test_invalid_transcript_entries_are_reported_without_printing_content(self):
        path = write(self.home / "events.jsonl", 'private data\n42\n{"type":"session_meta","payload":{"cli_version":"2"}}\n')
        result = self.stop("codex", "s6", transcript_path=str(path), stop_hook_active=True)
        self.assertIn("line 1", result.stderr)
        self.assertIn("line 2", result.stderr)
        self.assertNotIn("private data", result.stderr)
        self.assertEqual(rows(self.root)[0]["tool_version"], "2")

    def test_invalid_posit_extensions_are_reported(self):
        path = self.home / ".positron/extensions/extensions.json"
        for value in ("{", "{}"):
            write(path, value)
            result = self.stop("posit-assistant", "s7", stop_hook_active=True)
            self.assertIn("extensions.json", result.stderr)
            self.assertEqual(rows(self.root)[0]["tool_version"], "")

    def test_asks_once_for_the_purpose_when_files_changed(self):
        done = self.stop("codex", "s4")
        self.assertEqual(json.loads(done.stdout)["decision"], "block")
        self.assertIn("--session s4", json.loads(done.stdout)["reason"])
        self.assertEqual(self.stop("codex", "s4", stop_hook_active=True).stdout, "")
        run([self.root / "tools" / "ai_log.py", "purpose", "data cleaning", "--session", "s4"], self.env)
        self.assertEqual(self.stop("codex", "s4").stdout, "")

    def test_does_not_ask_when_nothing_changed(self):
        git(self.root, self.env, "add", "-A")
        git(self.root, self.env, "commit", "-q", "-m", "Set up the project")
        self.assertEqual(self.stop("claude-code", "s5").stdout, "")


class BrokenInputTest(unittest.TestCase):
    def test_input_that_is_not_json(self):
        root, env = project(self)
        done = run([root / "tools" / "hook.py", "codex"], env, cwd=root, stdin="not json")
        self.assertEqual(done.returncode, 1)
        self.assertIn("not JSON", done.stderr)

    def test_a_missing_or_broken_config(self):
        root, env = project(self)
        write(root / "tools" / "config.json", "{")
        done = hook(root, env, "claude-code", shell("git status"))
        self.assertEqual(done.returncode, 1)
        self.assertIn("config.json is not valid JSON", done.stderr)
        (root / "tools" / "config.json").unlink()
        self.assertIn("config.json is missing", hook(root, env, "claude-code", shell("ls")).stderr)

    def test_an_unknown_tool_name(self):
        root, env = project(self)
        done = run([root / "tools" / "hook.py", "cursor"], env, cwd=root, stdin="{}")
        self.assertEqual(done.returncode, 1)
        self.assertIn("Usage", done.stderr)


if __name__ == "__main__":
    unittest.main()
