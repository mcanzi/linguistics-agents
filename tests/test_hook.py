import csv
import json
import os
import shutil
import subprocess
import unittest

from tests.helpers import HARNESSES, SKILL, configure, git, hook, project, run, tool_command, without_language, write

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
    @unittest.skipIf(os.name == "nt", "uses the POSIX hook commands")
    def test_installed_commands_in_a_folder_with_spaces(self):
        root, env = project(self, "--harness", "codex", "--harness", "posit-assistant",
                            "--harness", "claude-code", name="study with spaces")
        env.update(CLAUDE_PROJECT_DIR=str(root), PA_PROJECT_DIR=str(root))
        for path in (".codex/hooks.json", ".posit/assistant/settings.json", ".claude/settings.json"):
            hooks = json.loads((root / path).read_text())["hooks"]
            for event, expected in (("SessionStart", 0), ("PreToolUse", 2)):
                payload = dict(shell("cat data/raw/test.csv"), cwd=str(root), session_id=path, hook_event_name=event)
                command = hooks[event][0]["hooks"][0]["command"]
                done = subprocess.run(["sh", "-c", command], cwd=root / "analysis", env=env,
                                      input=json.dumps(payload), capture_output=True, text=True)
                self.assertEqual(done.returncode, expected, done.stderr)
                if expected:
                    self.assertIn("personal data", done.stderr)

    def test_two_agents_can_use_the_same_session_id(self):
        root, env = project(self)
        start = dict(hook_event_name="SessionStart", session_id="s1", model="one")
        self.assertEqual(hook(root, env, "codex", start).returncode, 0)
        call = dict(shell("pwd"), model="two")
        self.assertEqual(hook(root, env, "hermes", call).returncode, 0)
        self.assertEqual([r["tool"] for r in rows(root)], ["Codex", "Hermes Agent"])
        self.assertEqual(hook(root, env, "hermes", dict(start, model="two")).returncode, 0)
        self.assertEqual([(r["tool"], r["model"]) for r in rows(root)], [("Codex", "one"), ("Hermes Agent", "two")])
        log = [root / "tools/ai_log", "purpose", "analysis", "--session", "s1"]
        self.assertIn("--tool", run(log, env).stderr)
        self.assertEqual(run([*log, "--tool", "Codex"], env).returncode, 0)
        self.assertEqual([r["purpose"] for r in rows(root)], ["analysis", ""])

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

    def test_tool_calls_log_a_session_whose_hooks_started_during_it(self):
        root, env = project(self, "--harness", "claude-code")
        for _ in range(2):
            done = hook(root, env, "claude-code", shell("ls"))
            self.assertEqual(done.returncode, 0, done.stderr)
        [row] = rows(root)
        self.assertEqual((row["tool"], row["session"]), ("Claude Code", "s1"))
        self.assertTrue(row["skill_version"])
        hook(root, env, "claude-code", {**shell("ls"), "session_id": ""})
        self.assertEqual(len(rows(root)), 1)

    def test_a_broken_log_leaves_the_raw_data_protected(self):
        root, env = project(self)
        write(root / "data" / "raw" / "speakers.csv", "name\n")
        write(root / "ai_usage.csv", "not,the,log\n")
        self.assertEqual(hook(root, env, "claude-code", shell("cat data/raw/speakers.csv")).returncode, 2)
        repair = hook(root, env, "claude-code", tool_call("Edit", file_path=str(root / "ai_usage.csv")))
        self.assertEqual(repair.returncode, 0, repair.stderr)
        self.assertIn("lacks the columns", repair.stderr)
        self.assertEqual(hook(root, env, "claude-code", shell("git commit -m x")).returncode, 2)

    def test_a_program_without_a_language_setting(self):
        root, env = project(self)
        log = write(root / "ai_usage.csv", "date,tool,tool_version,model,skill_version,session,purpose\n"
                    "2026-12-14,chat,,model,,s1,Überblick über /ʃ/\n")
        bare = without_language(env)
        self.assertEqual(hook(root, bare, "codex", {"hook_event_name": "SessionStart", "session_id": "s2"}).returncode, 0)
        self.assertIn("Überblick über /ʃ/\n", log.read_text(encoding="utf-8"))
        done = hook(root, bare, "codex", shell("cat analysis/Größe.md"))
        self.assertEqual((done.returncode, done.stderr), (0, ""))

    def test_makes_new_raw_files_read_only(self):
        root, env = project(self)
        raw = write(root / "data" / "raw" / "new.wav", "RIFF")
        hook(root, env, "codex", {"hook_event_name": "SessionStart", "session_id": "s2"})
        self.assertFalse(os.access(raw, os.W_OK))


class HookCase(unittest.TestCase):
    def setUp(self):
        """A project whose session s1, the session of every tool call here, has started and has a purpose."""
        self.root, self.env = project(self)
        hook(self.root, self.env, "claude-code", {"hook_event_name": "SessionStart", "session_id": "s1"})
        run([self.root / "tools" / "ai_log", "purpose", "tests", "--session", "s1"], self.env)

    def assertRefused(self, harness, event, refused=True):
        """Runs the hook on a tool call, checks that it was refused or allowed, and returns the reason given."""
        done = hook(self.root, self.env, harness, event)
        self.assertEqual(done.returncode, 2 if refused else 0, (event, done.stderr))
        self.assertNotIn("Usage: hook", done.stderr)
        return done.stderr


class PiTest(HookCase):
    def setUp(self):
        self.root, self.env = project(self, "--personal-data", "yes")
        self.raw = "data/raw/speakers.csv"
        write(self.root / self.raw, "speaker,word\nS01,invented\n")
        self.session = dict(session_id="s1", model="ollama/example", provider="ollama",
                            api="openai-completions", endpoint="http://localhost:11434/v1")
        self.approved = dict(self.session, local_approval=self.session)
        self.read = tool_call("read", path=self.raw)
        self.listing = tool_call("ls", path="data/raw")

    def assertPrivate(self, event):
        self.assertIn("personal data", self.assertRefused("pi", event))

    def test_local_model_name_alone_does_not_grant_access(self):
        for event in (self.read, self.listing, tool_call("grep", path=".", pattern="x"),
                      tool_call("find", path=".", pattern="*.csv"),
                      shell("head " + self.raw)):
            with self.subTest(tool=event["tool_name"]):
                self.assertPrivate(dict(event, **self.session))

    def test_approval_only_applies_to_the_current_session_and_model(self):
        for change in (dict(session_id="s2"), dict(session_id=""), dict(model="remote/example"), dict(model=""),
                       dict(provider="changed"), dict(api="changed"),
                       dict(endpoint="http://127.0.0.1:8000/v1"), dict(local_approval=True),
                       dict(local_approval={}), dict(local_approval=None)):
            with self.subTest(event_change=change):
                self.assertPrivate({**self.read, **self.approved, **change})

    def test_matching_approval_cannot_override_an_unsafe_environment(self):
        for change in (dict(endpoint="https://localhost.example.org/v1"), dict(endpoint=""),
                       dict(endpoint="http://localhost@remote.example/v1"), dict(endpoint="http://192.168.1.1"),
                       dict(endpoint="http://127.0.0.1:90000/"), dict(session_id="")):
            with self.subTest(environment=change):
                current = {**self.session, **change}
                self.assertPrivate(dict(self.read, **current, local_approval=current))
        missing = dict(self.approved)
        del missing["endpoint"]
        self.assertPrivate(dict(self.read, **missing))

    def test_incomplete_approval_identity_is_refused(self):
        for key in ("provider", "api"):
            with self.subTest(key=key):
                current = self.session.copy()
                del current[key]
                self.assertPrivate(dict(self.read, **current, local_approval=current))

    def test_local_access_is_independent_of_the_provider(self):
        for endpoint in ("http://127.0.0.1:1234/v1", "http://[::1]:8080", "https://localhost:3000/api"):
            with self.subTest(endpoint=endpoint):
                current = dict(self.session, model="another-provider/example", provider="another-provider", endpoint=endpoint)
                self.assertRefused("pi", dict(self.read, **current, local_approval=current), False)

    def test_other_agents_cannot_reuse_pi_approval(self):
        event = dict(shell("head " + self.raw), **self.approved)
        for harness in set(HARNESSES) - {"pi"}:
            self.assertIn("personal data", self.assertRefused(harness, event))

    def test_approved_reads_and_analysis_leave_no_project_permission(self):
        config = self.root / "tools/config.json"
        before = config.read_bytes()
        analysis = shell(f"Rscript -e 'nrow(read.csv(\"{self.raw}\"))'")
        for event in (self.read, self.listing, analysis):
            self.assertRefused("pi", dict(event, **self.approved), False)
        self.assertEqual(config.read_bytes(), before)
        self.assertPrivate(dict(self.read, **self.session))

    def test_approval_keeps_raw_files_and_tools_read_only(self):
        extension = tool_call("write", path=".pi/extensions/linguistics-agents.js")
        self.assertIn("Pi extension", self.assertRefused("pi", dict(extension, **self.approved)))
        for event in (tool_call("edit", path=self.raw), tool_call("write", path="tools/config.json"),
                      shell("rm " + self.raw), shell("echo x > " + self.raw)):
            reason = self.assertRefused("pi", dict(event, **self.approved))
            self.assertIn("tools/" if event["tool_name"] == "write" else "never changed", reason)

    def test_inline_changes_are_refused_after_approval(self):
        for command in ("""python -c "open('data/raw/speakers.csv', 'w')" """,
                        """Rscript -e "unlink('tools/config.json')" """,
                        """Rscript -e "saveRDS(1,'data/raw/out.rds')" """,
                        """Rscript -e "cat('a',file='tools/config.json')" """,
                        "Rscript --vanilla /skill/scripts/run.R new_project . --personal-data no"):
            self.assertRefused("pi", dict(shell(command), **self.approved))

    def test_local_approval_keeps_computed_destinations_protected(self):
        for code, refused in (("read.csv(file.path('data','raw','speakers.csv'))", False),
                              ("write.csv(x, file.path('data','raw','speakers.csv'))", True),
                              ("unlink(c('data/raw/x','output/a'))", True),
                              ("write.csv(x,normalizePath('data/raw/speakers.csv'))", True),
                              ("file.remove(c('tools/config.json'))", True),
                              ("writeLines('hello', file('data/raw/demo.txt'))", True),
                              ("con <- file(file.path('data','raw','x')); write.csv(x,con)", True),
                              ("writeLines('hello', file('output/report.txt'))", False),
                              ("file(file.path('data','raw','speakers.csv'),'w')", True),
                              ("file(file.path('data','raw','speakers.csv'), open='r')", False),
                              ("text <- paste0('report ', i); writeLines(text,'output/report.txt')", False),
                              ("saveRDS(x, here::here('tools','tmp.rds'))", True),
                              ("p <- file.path('data','raw','x'); writeLines('test',p)", True),
                              ("read.csv(file.path('data','raw','x')) |> write.csv(file.path('output','x'))", False),
                              ("write.csv(x, file.path('output','means.csv'))", False)):
            with self.subTest(code=code):
                self.assertRefused("pi", dict(shell(f'Rscript -e "{code}"'), **self.approved), refused)

    def test_multiline_writes(self):
        for command, code in (("Rscript", "write.csv(x,\n 'data/raw/file.csv')"),
                              ("python", "open(\n 'tools/run.R', 'w')")):
            with self.subTest(code=code):
                self.assertRefused("pi", dict(shell(command + " - <<'END'\n" + code + "\nEND"), **self.approved))

    def test_inline_parent_changes(self):
        for command in ("touch tools/extra.R", "Rscript -e \"unlink('data', recursive=TRUE)\"",
                        "python -c \"shutil.rmtree('data')\"", "Rscript -e \"unlink('.pi', recursive=TRUE)\""):
            with self.subTest(command=command):
                self.assertRefused("pi", dict(shell(command), **self.approved))

    def test_inline_derived_output(self):
        for command in ("""Rscript -e "read.csv('data/raw/speakers.csv') |> write.csv('data/out.csv')" """,
                        """Rscript -e "x=read.csv('data/raw/speakers.csv'); write.csv(x,'data/out.csv')" """,
                        """python -c "x=open('data/raw/speakers.csv').read(); open('output/x','w').write(x)" """):
            self.assertRefused("pi", dict(shell(command), **self.approved), False)

    def test_approval_keeps_commit_checks_for_personal_data(self):
        write(self.root / "output/sample.wav", "RIFF")
        write(self.root / "output/contacts.csv", "email\n")
        git(self.root, self.env, "add", "-f", self.raw, "output/sample.wav", "output/contacts.csv")
        reason = self.assertRefused("pi", dict(shell("git commit -m Study"), **self.approved))
        for problem in ("is raw data", "is a recording", "(email)"):
            self.assertIn(problem, reason)

    def test_local_session_is_logged_without_raw_contents(self):
        for name in ("SessionStart", "Stop"):
            done = hook(self.root, self.env, "pi", dict(self.approved, hook_event_name=name))
            self.assertEqual(done.returncode, 0, done.stderr)
            self.assertNotIn("invented", done.stdout + done.stderr)
            if name == "SessionStart":
                self.assertIn("read-only", done.stdout)
                self.assertNotIn("Do not open", done.stdout)
                search = tool_call("grep", path="data/raw", pattern="invented")
                self.assertRefused("pi", dict(search, **self.approved), False)
        [row] = rows(self.root)
        self.assertEqual((row["tool"], row["model"], row["session"]), ("Pi", self.session["model"], "s1"))
        self.assertNotIn("invented", str(row))


@unittest.skipUnless(shutil.which("node"), "requires Node to load the Pi extension")
class PiExtensionTest(unittest.TestCase):
    def test_pi_blocks_unapproved_reads_and_hook_failures(self):
        root, env = project(self, "--harness", "pi", name="local study")
        env["HOME"] = env["USERPROFILE"] = str(root.parent)
        write(root / "data/raw/speakers.csv", "speaker\nS01\n")
        probe = """
import assert from "node:assert/strict"
import { renameSync } from "node:fs"
import { syncBuiltinESMExports } from "node:module"
import os from "node:os"
import { pathToFileURL } from "node:url"
import setup from "./.pi/extensions/linguistics-agents.js"
const handlers = new Map()
const raw = "data/raw/speakers.csv"
const local = "http://localhost:11434/v1"
const entries = []
let allowed = false
let prompts = 0
let aborted = false
let closed = false
let override
let warning
os.networkInterfaces = () => ({ wifi: [{ internal: false }] })
syncBuiltinESMExports()
process.argv = ["node", "pi"]
const ctx = {
  cwd: process.cwd(), hasUI: true, mode: "tui",
  ui: { confirm: async (_, text) => { prompts++; warning = text; return allowed }, notify() {} },
  abort() { aborted = true }, shutdown() { closed = true },
  modelRegistry: { getApiKeyAndHeaders: async () => ({ ok: true, baseUrl: override }) },
  model: { provider: "ollama", api: "openai-completions", id: "example", baseUrl: local },
  sessionManager: { getEntries: () => entries, getSessionId: () => "s1", getSessionFile: () => "history.jsonl" }
}
const load = () => {
  handlers.clear()
  setup({
    appendEntry: (customType, data) => entries.push({ type: "custom", customType, data }),
    on: (name, handler) => handlers.set(name, handler)
  })
}
load()
const start = () => handlers.get("session_start")({ type: "session_start", reason: "startup" }, ctx)
await start()
const read = path => handlers.get("tool_call")({ type: "tool_call", toolName: "read", input: { path } }, ctx)
const privateRead = async (path = raw) => assert.equal((await read(path))?.block, true)
await privateRead()
await privateRead(pathToFileURL(raw).href)
await privateRead("~/local\\u00a0study/" + raw)
await privateRead(process.cwd().replace("local study", "local\\u00a0study") + "/" + raw)
assert.equal(prompts, 1)
for (const risk of [/forward/i, /saved/i, /tools/i]) assert.match(warning, risk)
allowed = true
override = "https://localhost.example.org/v1"
await start()
await privateRead()
override = undefined
ctx.mode = "rpc"
await start()
await privateRead()
ctx.mode = "tui"
ctx.model.provider = "independent"
ctx.model.baseUrl = "http://127.0.0.1:8000/v1"
await start()
assert.equal(prompts, 2)
assert.ok(!(await read(raw))?.block)
assert.equal((await handlers.get("session_before_fork")({}, ctx)).cancel, true)
const request = () => handlers.get("before_provider_request")({ payload: { model: "example", text: "private" } }, ctx)
const withheld = async () => assert.deepEqual(await request(), {})
assert.equal(await request(), undefined)
assert.ok(!aborted && !closed)
renameSync("tools/run.R", "tools/missing.R")
await privateRead("README.md")
renameSync("tools/missing.R", "tools/run.R")
assert.equal((await handlers.get("session_before_switch")({}, ctx)).cancel, true)
ctx.model.id = "different"
await withheld()
assert.ok(aborted && closed)
ctx.model.id = "example"
await privateRead()
const restart = async () => {
  aborted = closed = false
  load()
  const previous = prompts
  await start()
  assert.equal(prompts, previous + 1)
  assert.ok(!(await read(raw))?.block)
}
await restart()
override = local
await privateRead()
override = undefined
await privateRead()
assert.ok(aborted && closed)
await restart()
await handlers.get("model_select")({}, ctx)
assert.ok(aborted && closed)
await withheld()
await restart()
await handlers.get("session_shutdown")({ reason: "reload" }, ctx)
assert.ok(aborted && closed)
assert.ok(entries.length > 0)
assert.ok(!JSON.stringify(entries).includes("http"))
for (const mode of ["rpc", "print", "tui"]) {
  allowed = aborted = closed = false
  ctx.mode = mode
  load()
  await start()
  assert.equal((await handlers.get("input")({}, ctx)).action, "handled")
  await withheld()
  assert.equal((await handlers.get("session_before_compact")({}, ctx)).cancel, true)
  await privateRead()
}
allowed = true
override = "https://example.org/v1"
load()
await start()
await withheld()
await privateRead()
override = undefined
renameSync("tools/run.R", "tools/missing.R")
load()
await start()
await withheld()
await privateRead()
renameSync("tools/missing.R", "tools/run.R")
await restart()
assert.equal((await handlers.get("cache_warming_decision")({}, ctx)).action, "stop")
assert.ok((await handlers.get("tool_call")({ toolName: "codemode", input: {} }, ctx)).block)
ctx.model.provider = "changed"
await withheld()
await restart()
ctx.sessionManager.getSessionId = () => "s2"
await privateRead()
await withheld()
ctx.model.api = "azure-openai-responses"
process.env.AZURE_OPENAI_BASE_URL = "https://example.org"
load()
await start()
await privateRead()
delete process.env.AZURE_OPENAI_BASE_URL
ctx.model.api = "pi-virtual"
load()
await start()
await privateRead()
"""
        result = subprocess.run(["node", "--input-type=module"], input=probe, text=True, capture_output=True,
                                cwd=root, env=env, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)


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

    def test_raw_data_in_other_letter_case(self):
        self.check_commands("codex", True, "Rscript -e 'read.csv(\"Data/Raw/speakers.csv\")'")
        if not (self.root / "DATA").exists():
            self.skipTest("this disk tells DATA from data")
        for call in (tool_call("Read", file_path="DATA/RAW/speakers.csv"),
                     tool_call("Write", file_path=str(self.root / "Data" / "Raw" / "new.csv")),
                     tool_call("Edit", file_path="Tools/config.json")):
            self.assertRefused("claude-code", call)
        self.check_commands("codex", True, "cat DATA/RAW/speakers.csv", "rm -rf DATA/RAW", "mv DATA backup",
                            "ls -R Data", "cat Data/r?w/speakers.csv", "echo x > TOOLS/config.json")
        self.check_commands("codex", False, "cat README.MD", "ls Analysis")

        configure(self.root, raw="DATA/RAW")
        write(self.root / "export.csv", "id\n")
        self.check_commands("codex", False, "mv -n export.csv DATA/RAW/",
                            tool_command("workflow") + " check --fingerprint DATA/RAW/speakers.csv")

    def test_changes_to_raw_data_are_refused(self):
        self.assertIn("never changed", self.assertRefused("claude-code", tool_call("Edit", file_path=str(self.raw))))
        self.assertRefused("claude-code", tool_call("Write", file_path=str(self.root / "data" / "raw" / "x.csv")))
        patch = "*** Begin Patch\n*** Update File: data/raw/speakers.csv\n@@\n-name\n+id\n*** End Patch\n"
        self.assertRefused("codex", tool_call("apply_patch", command=patch))
        self.assertRefused("claude-code", tool_call("Write", file_path=str(self.root / "data" / "clean.csv")), False)
        patch = "*** Begin Patch\n*** Add File: analysis/01.R\n+read.csv('data/raw/speakers.csv')\n*** End Patch\n"
        self.assertRefused("codex", tool_call("apply_patch", command=patch), False)

    def test_command_workdir(self):
        for folder in ("data/raw", str(self.raw.parent)):
            self.assertRefused("codex", tool_call("exec_command", cmd="cat speakers.csv", workdir=folder))
        self.assertRefused("codex", tool_call("exec_command", cmd="cat speakers.csv", workdir="analysis"), False)
        self.assertRefused("codex", tool_call("exec_command", cmd="rm config.json", workdir="tools"))

    def test_parent_changes(self):
        for personal in (True, False):
            configure(self.root, personal_data=personal)
            self.check_commands("codex", True, "mv data backup", "rm -rf da?a", "git mv data old")
            self.check_commands("codex", False, "mv analysis backup", "mv report.txt data/")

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

    def test_find_and_options_of_wrappers_cannot_hide_a_deletion(self):
        configure(self.root, personal_data=False)
        for command in ("find data/raw -name '*.csv' -delete", "find data/raw -type f -exec rm {} +",
                        r"find data/raw -exec echo {} \; -delete", r"find data/raw -type f -exec rm {} \;",
                        "find data -name '*.csv' -delete", "find data -type f -execdir /bin/rm {} +",
                        "find . -exec sudo -n rm {} +", "sudo -n rm data/raw/speakers.csv",
                        "sudo -u root rm data/raw/speakers.csv", "env -i rm data/raw/speakers.csv",
                        "xargs -0 -n 1 rm data/raw/speakers.csv", "sudo -n git reset --hard"):
            self.assertRefused("claude-code", shell(command))
        for command in ("find data/raw -name '*.csv'", "find data/raw -type f -exec wc -l {} +",
                        "find output -name '*.tmp' -delete", "env -i ls data/raw", "xargs -n 1 wc -l data/raw/speakers.csv",
                        "command -v rm", r"find data/raw -type f -exec chmod a-w {} \;"):
            self.assertRefused("claude-code", shell(command), False)

    def test_line_continuations_within_words_and_between_arguments(self):
        for newline in ("\n", "\r\n"):
            join = "\\" + newline
            with self.subTest(newline=newline):
                command = f"git pu{join}sh origin main {join} --fo{join}rce"
                reason = self.assertRefused("claude-code", shell(command))
                self.assertIn("forced push", reason)
                self.assertRefused("claude-code", shell(f'git push origin main "--fo{join}rce"'))
                self.assertRefused("claude-code", shell(f"git sta{join}tus {join} --short"), False)

    def test_continued_lines_and_pipes_cannot_hide_a_deletion(self):
        configure(self.root, personal_data=False)
        for command in ("cd data && \\\n  rm raw/speakers.csv", "env \\\n  rm data/raw/speakers.csv",
                        "ls output | \\\n  tee data/raw/speakers.csv", "git status && \\\n  git push --force",
                        "git push origin main \\\n  --force", "find data/raw -type f -print0 | xargs -0 rm",
                        r"find \( -name '*.csv' \) -delete", "sudo --user root rm data/raw/speakers.csv",
                        "bash -c 'rm data/raw/speakers.csv'", "sh -lc 'ls && rm data/raw/speakers.csv'",
                        "find data/raw -exec sh -c 'rm \"$1\"' _ {} +"):
            self.assertRefused("claude-code", shell(command))
        for command in ("ls \\\n  output", "find data/raw -type f | xargs wc -l",
                        "find data/raw -type f | xargs chmod a-w", "find output -type f | xargs rm",
                        "bash -c 'head data/raw/speakers.csv'", "sh -c 'rm output/x.csv'", "bash -c", "bash"):
            self.assertRefused("claude-code", shell(command), False)
        configure(self.root, personal_data=True)
        self.assertRefused("claude-code", shell(r"find \( -name '*.csv' \) -print"))

    def test_import_only_new_files(self):
        write(self.root / "export.csv", "id\n")
        write(self.root / "speakers.csv", "id\n")
        for personal in (True, False):
            configure(self.root, personal_data=personal)
            for destination in ("data/raw/", "data/raw/new.csv"):
                for separator in ("", "-- "):
                    self.assertRefused("codex", shell(f"mv -n {separator}export.csv {destination}"), False)
            self.assertRefused("codex", shell("mkdir -p data/raw && mv -n export.csv data/raw/ && ls data"), False)
            for command in ("mkdir -p data/raw && mv export.csv data/raw/", "mv -n -- -i export.csv data/raw/",
                            "mv -n $FILE data/raw/"):
                self.assertIn("mv -n FILE data/raw/ from the project root, with no other options and none of the "
                              "characters $ ` * ? [ { } in the command.", self.assertRefused("codex", shell(command)))
            elsewhere = shell("mv -n export.csv data/raw/")
            elsewhere["cwd"] = str(self.root.parent)
            self.assertIn(f"runs in {self.root.parent}, outside the project", self.assertRefused("codex", elsewhere))
            elsewhere = shell(f"cd {self.root} && mv export.csv data/raw/")
            elsewhere["cwd"] = str(self.root.parent)
            self.assertNotIn("outside the project", self.assertRefused("codex", elsewhere))
            for command in ("mv export.csv data/raw/", "mv -n speakers.csv data/raw/",
                            "mv -n export.csv data/raw/speakers.csv", "mv -n tools/config.json data/raw/",
                            "mv -n data/raw/speakers.csv data/raw/new.csv", "mv -n *.csv data/raw/"):
                self.assertRefused("codex", shell(command))

    def test_fingerprint_only_with_project_workflow(self):
        command = tool_command("workflow") + " check --fingerprint data/raw/speakers.csv"
        for prefix, suffix in (("", ""), ("", " 2>&1 | tail -5"), ("ls && ", "; git status"),
                               (f"cd {self.root}; ", "")):
            self.assertRefused("claude-code", shell(prefix + command + suffix), False)
        for unsafe in (command.replace("tools/", ""), command.replace("check", "archive"),
                       command + " > data/raw/new.csv", command + " && cat data/raw/speakers.csv",
                       command.replace("speakers.csv", "*.csv")):
            self.assertRefused("claude-code", shell(unsafe))
        self.assertRefused("claude-code", shell(command + "; for f in a b; do shasum -a 256 $f; done"), False)
        self.assertIn("--fingerprint FILE from the project root, with none of the characters",
                      self.assertRefused("claude-code", shell(command.replace("speakers.csv", "*.csv"))))
        self.assertRefused("claude-code", shell("cd analysis && " + command))

    def check_commands(self, harness, refused, *commands):
        for command in commands:
            with self.subTest(command=command):
                self.assertRefused(harness, shell(command), refused)

    def test_commands_that_only_name_raw_data(self):
        self.check_commands("claude-code", False,
            "mkdir -p data/raw", "git check-ignore -v data/raw/speakers.csv", "echo data/raw/",
            "printf 'execute-dir: project # so data/raw/ works\\n' > _quarto.yml && quarto render | tail",
            "cat <<'EOF' > _quarto.yml\nproject:\n  # paths such as data/raw/\nEOF\n",
            "rsync -a --exclude 'data/raw/' ./ ../copy/", "grep -r --exclude=data/raw x analysis")
        self.check_commands("claude-code", True,
            "echo data/raw/speakers.csv | xargs cat", "echo data/raw/*",
            "echo $(cat data/raw/speakers.csv)", "printf '%s' \"$(< data/raw/speakers.csv)\"",
            "mkdir -p data/raw && cat data/raw/speakers.csv",
            "mkdir -m 777 data/raw/new", "git check-ignore --stdin < data/raw/speakers.csv",
            "git -c core.fsmonitor='cat data/raw/speakers.csv' check-ignore x",
            "env NAME=data/raw/speakers.csv mkdir new", "echo x < data/raw/speakers.csv",
            "cat <<'EOF' | sh\ncat data/raw/speakers.csv\nEOF\n",
            "cat <<'EOF' > data/raw/new.csv\nx\nEOF\n",
            "rsync -a --exclude 'data/raw/' data/raw/ ../copy/", "cat $(echo data/raw/speakers.csv)",
            "git check-ignore data/raw/speakers.csv | xargs cat", "printf -v name data/raw/speakers.csv",
            "(echo data/raw/speakers.csv; echo x) | xargs cat",
            "xargs cat < <(echo data/raw/speakers.csv)",
            "echo data/raw/speakers.csv > /dev/stdout | xargs cat",
            "echo data/raw/speakers.csv 1> /dev/null | xargs cat",
            "cat <<'EOF' > /dev/stdout | sh\ncat data/raw/speakers.csv\nEOF\n")

    def test_exceptions_are_limited_to_literal_arguments_of_the_expected_program(self):
        self.check_commands("claude-code", True,
            "cat -- --exclude data/raw/speakers.csv", "grep -- --exclude data/raw/speakers.csv",
            "xargs echo data/raw/speakers.csv", "./echo data/raw/speakers.csv",
            "echo data/raw/speakers.csv > log 1>&2 |& xargs cat",
            "echo data/raw/speakers.csv | cat > log", "echo x &> data/raw/speakers.csv",
            "test -e x >| data/raw/speakers.csv", "grep < README.md data/raw data/raw/speakers.csv",
            "cat > log <<'END' | sh\ncat data/raw/speakers.csv\nEND",
            "cat <<'END' > >(sh)\ncat data/raw/speakers.csv\nEND")

    def test_recursive_search_options_cannot_hide_the_search_root(self):
        self.check_commands("codex", True,
            "grep -r --exclude-dir=raw/ x .", "grep -r -e --exclude-dir=raw .",
            "grep -r -- x . --exclude-dir=raw", "grep -d recurse x .", "grep data/raw/speakers.csv . -e x",
            "grep -r x > results.txt", "rg --no-ignore-vcs --files .",
            "grep -r x $PWD", "ls -R **", "cat **/speakers.csv")

    def test_configured_folder_and_search_tools(self):
        configure(self.root, raw="private/input")
        write(self.root / "private/input/table.csv", "id\n")
        self.check_commands("codex", False,
            "echo private/input/", "grep -r --exclude-dir=input x .",
            "grep -r x analysis > log", "grep -n private/input notes.txt")
        self.check_commands("codex", True,
            "cat private/input/table.csv", "find private", "grep -r --exclude-dir=raw x .",
            "cd private && cat input/table.csv")
        for tool, key in (("Glob", "pattern"), ("Grep", "glob")):
            self.assertRefused("claude-code", tool_call(tool, **{key: "private/input/*.csv"}))
            self.assertRefused("claude-code", tool_call(tool, path="analysis", **{key: "*.R"}), False)

    def test_search_tools_cannot_scan_parents_of_personal_data(self):
        for tool in ("Grep", "Glob"):
            for options in ({}, {"path": "data"}, {"path": "data/raw"}):
                with self.subTest(tool=tool, options=options):
                    self.assertRefused("claude-code", tool_call(tool, pattern="x", **options))
            self.assertRefused("claude-code", tool_call(tool, pattern="x", path="analysis"), False)
        for pattern, refused in (("analysis/*.R", False), ("**/*.csv", True), ("data/*/x", True),
                                 ("{analysis,data}/**", True)):
            with self.subTest(pattern=pattern):
                self.assertRefused("claude-code", tool_call("Glob", pattern=pattern), refused)

    def test_search_checks_the_spelling_on_disk(self):
        raw = self.root / "data/raw"
        if not (self.root / "data/Raw").exists():
            self.skipTest("this disk distinguishes letter case")
        raw.rename(self.root / "data/Raw")
        for command in ("rg x", "fd speakers"):
            self.assertRefused("codex", shell(command))
        self.assertIn("not ignored", run(["tools/workflow", "doctor"], self.env, cwd=self.root).stdout)

    def test_search_requires_an_ignored_raw_folder(self):
        self.assertRefused("codex", shell("rg -g '*.csv' x ."))
        self.assertRefused("codex", shell("fd -I -e csv demo"))
        self.assertRefused("codex", shell("fd -I -e csv demo analysis"), False)
        (self.root / ".gitignore").unlink()
        self.assertRefused("codex", shell("rg x"))
        write(self.root / ".gitignore", "*.log\n")
        for command in ("rg x", "rg --files", "fd x .", "rg x data", "rg -e x", "rg --type csv x",
                        "rg --files --iglob '*.csv'", "rg --regexp=x", "rg --max-count 2 x",
                        "rg --context 2 x", "rg --encoding utf-8 x", "fd --threads 2 x", "fd -e csv demo"):
            with self.subTest(command=command):
                self.assertRefused("hermes", tool_call("terminal", command=command))
        self.assertRefused("posit-assistant", tool_call("grep", pattern="x"))
        self.assertRefused("codex", shell("rg x analysis"), False)
        self.assertRefused("posit-assistant", tool_call("search", path="analysis"), False)

    def test_inline_r_paths_are_checked_without_running_the_code(self):
        for code in ("read.csv(file.path('data','raw','speakers.csv'))", "read.csv(here::here('data','raw','x'))",
                     "p <- 'data'; read.csv(file.path(p,'raw','x'))", "list.files('data',recursive=TRUE)",
                     "read.csv(paste0('data/','raw/', id, '.csv'))",
                     "read.csv(paste0('data/', 'raw/', 'speakers.csv'))"):
            with self.subTest(code=code):
                self.assertRefused("posit-assistant", tool_call("executeCode", language="r", code=code))
                self.assertRefused("hermes", tool_call("terminal", command=f'Rscript -e "{code}"'))
        self.assertRefused("posit-assistant", tool_call("executeR", code="read.csv(file.path('output', 'x'))"), False)
        self.assertRefused("posit-assistant", tool_call("executeR", code="list.dirs('analysis')"), False)
        code = "read.csv(file.path('output', file.create('unexpected')))"
        self.assertRefused("posit-assistant", tool_call("executeR", code=code))
        self.assertFalse((self.root / "unexpected").exists())

    def test_recursive_copies_with_exclusions(self):
        self.check_commands("hermes", True, "tar -czf output/archive.tar.gz --exclude=.git .",
                            "rsync -av --exclude=.git . ../copy/", "rsync -a clean/ tools/",
                            "rsync -a clean/ data/raw/", "rsync -a --exclude=data/raw/ data/ ../copy/",
                            "rsync -a --exclude=data/raw/ data/ ./ ../copy/")
        self.check_commands("hermes", False, "rsync -a --exclude=data/raw/ ./ ../copy/")

    def test_copies_of_the_raw_folder(self):
        self.check_commands("claude-code", True,
            "tar czf x.tgz data", "tar -czf x.tgz .", "zip -r x.zip data", "cp -r data backup", "rsync -a data /tmp/")
        self.check_commands("claude-code", False,
            "tar czf x.tgz analysis", "tar xzf x.tgz -C data", "zip -r x.zip analysis R", "cp -r analysis backup",
            "cp -R output/figures data", "zip x.zip README.md")

    def test_malformed_commands_are_blocked(self):
        self.check_commands("codex", True,
            None, {}, [], ["cat", None], "cat a\x00b", "cat '" + "a" * 8000)

    def test_redirects_and_writes_are_checked_separately(self):
        self.check_commands("claude-code", True,
            "echo data/raw/speakers.csv \\\n | xargs cat",
            "grep -r > log x .", "grep -r x analysis > log .", "grep -r x . > log",
            "cd data && python3 - <<'END'\nopen('raw/speakers.csv')\nEND",
            "grep -r --exclude-dir=raw x . < data/raw/speakers.csv")
        configure(self.root, personal_data=False)
        self.check_commands("codex", True,
            "tee data/raw/speakers.csv", "cp README.md data/raw/speakers.csv",
            "cp README.md tools/other.py", "cp README.md tools/hook.R", "echo x &> data/raw/speakers.csv")

    def test_malformed_tool_input_stops_the_check(self):
        for event in (tool_call([], path="data/raw"), tool_call("Read"), tool_call("Write", path=[])):
            with self.subTest(event=event):
                self.assertRefused("claude-code", event)

    def test_text_that_looks_like_a_path(self):
        many = "{a,b} and " * 9
        self.check_commands("claude-code", False,
            f"gh issue create --title 'long' --body '{'x' * 5000}'", f"echo '{many}' | cat",
            """curl -d '{"a":{"b":1,"c":2},"d":[{"e":3,"f":4},{"g":5,"h":6}],"i":{"j":7,"k":{"l":8,"m":9}}}' localhost""",
            "python3 - <<'EOF'\nx = 2 ** 3\nEOF", "cat > notes.md <<EOF\nIt's $USER\nEOF",
            "# Check what's changed\ngit status # it's fine", "# Count the rows of data/raw\nRscript analysis/01.R")

    def test_long_paths_to_raw_data(self):
        configure(self.root, personal_data=False)
        detour = "analysis/../" * 600
        self.check_commands("claude-code", True, f"rm {detour}data/raw/speakers.csv", f"rm -r {self.root}/{detour}data")
        self.check_commands("claude-code", False, f"rm {detour}output/{'x' * 300}")

    def test_comments_and_documents_hide_no_command(self):
        configure(self.root, personal_data=False)
        remove = "rm data/raw/speakers.csv"
        document = "$(cat <<'EOF'\nit's\nEOF\n)"
        self.check_commands("claude-code", True,
            f"# it's\n{remove}", f"cat > a <<EOF\nit's\nEOF\n{remove}", f"cat > a <<EOF\n$({remove})\nEOF",
            f"echo `{remove}`", f'echo "{document}" && {remove}', f'echo "{document}" > data/raw/speakers.csv')

    def test_windows_line_endings(self):
        configure(self.root, personal_data=False)
        self.check_commands("claude-code", False,
            "ls\r\ngit status\r\n", "cat > notes.md <<'EOF'\r\nit's\r\nEOF\r\nls\r\n")
        self.check_commands("claude-code", True,
            "ls\r\nrm data/raw/speakers.csv\r\n", "cat > a <<'EOF'\r\nit's\r\nEOF\r\nrm data/raw/speakers.csv\r\n")

    def test_variables_that_the_command_sets(self):
        self.check_commands("claude-code", False,
            "for f in output/*.tmp; do rm \"$f\"; done", "TMP=output/tmp; mkdir -p $TMP; rm -rf $TMP",
            "ls -R $PWD/analysis")
        self.check_commands("claude-code", True,
            "D=data; cat $D/raw/speakers.csv", "for d in data; do ls ${d}/raw; done", "rm -rf \"$UNKNOWN\"")
        configure(self.root, personal_data=False)
        self.check_commands("claude-code", True,
            "for f in data/r*/*.csv; do sed -i '' 's/a/b/' \"$f\"; done", "T=tools; rm $T/hook.R",
            "export D=data; rm -r $D")

    def test_folders_of_subshells_and_other_programs(self):
        configure(self.root, personal_data=False)
        self.check_commands("claude-code", True,
            "(cd analysis && ls); rm -rf data", "cd analysis; cd -; rm -rf data", "pushd data && rm raw/speakers.csv",
            "git -C data rm raw/speakers.csv", "bash -c 'cd data; rm raw/speakers.csv'",
            "bash -c 'git push --force'", "sh -c 'rm \"$1\"' _ data/raw/speakers.csv", "eval 'rm -rf data'")
        self.check_commands("claude-code", False,
            "(cd data/raw && ls) && echo x > notes.md", "sh -c 'rm \"$1\"' _ output/x", "git -C data status")

    def test_programs_that_replace_files(self):
        configure(self.root, personal_data=False)
        raw = "data/raw/speakers.csv"
        self.check_commands("claude-code", True,
            f"perl -pi -e 's/a/b/' {raw}", f"perl -0777pi.bak -e 's/a/b/' {raw}", f"sed -Ei '' 's/a/b/' {raw}",
            f"sed --in-place 's/a/b/' {raw}", f"timeout -k 5 60 rm {raw}", f"nice -n 5 rm {raw}", f"gzip {raw}",
            f"sort -o {raw} {raw}", f"trash {raw}", f"chflags nouchg {raw}", "ln -sf x.R tools/hook.R",
            "rsync -a --delete clean/ data/raw/", "timeout 60 git push --force",
            "apply_patch <<'EOF'\n*** Begin Patch\n*** Delete File: tools/hook.R\n*** End Patch\nEOF")
        self.check_commands("claude-code", False,
            "sed -i '' 's#data/raw#data#; s/tools/scripts/' README.md", "perl -pi -e 's#data/raw#data#' README.md",
            f"gzip -c {raw} > output/speakers.csv.gz", "timeout 60 ls data/raw", "perl -MList::Util=sum -ne 1 " + raw,
            "rsync -a --delete data/raw/ ../backup/", "chmod a-w data/raw/*.csv")

    def test_how_deep_a_search_looks(self):
        self.check_commands("claude-code", False,
            "find . -maxdepth 2 -name '*.csv'", "tree -L 2",
            "grep -rn --include='*.R' -A3 --color=never --exclude-dir={.git,raw} library .",
            "grep -rn library --include='*.R' analysis R")
        self.check_commands("claude-code", True,
            "find . -maxdepth 3 -name '*.csv'", "find . -maxdepth 2 -exec grep -r x {} +", "tree -L 3",
            "fd -I speakers", "grep -rn --include='*.csv' S01 .")

    def test_tools_that_run_code_or_search(self):
        names = [group["matcher"] for name in ("claude-code", "posit-assistant") for group in
                 json.loads((SKILL / f"assets/hooks/{name}.json").read_text())["hooks"]["PreToolUse"]]
        self.assertTrue({"PowerShell", "powershell", "executeCode", "ls"} <= set("|".join(names).split("|")))
        for event, refused in (
                (tool_call("PowerShell", command="Get-Content data/raw/speakers.csv"), True),
                (tool_call("PowerShell", command="Get-ChildItem -Recurse"), True),
                (tool_call("PowerShell", command="Remove-Item `\n  -Recurse data"), True),
                (tool_call("PowerShell", command="Get-ChildItem analysis"), False),
                (tool_call("executeCode", language="r", code="read.csv('data/raw/speakers.csv')"), True),
                (tool_call("executeCode", language="r", code="x <- 2 ** 3"), False),
                (tool_call("ls", path="data/raw"), True), (tool_call("ls", path="data"), False),
                (tool_call("grep", pattern="x"), False), (tool_call("grep", pattern="x", includeGitignored=True), True),
                (tool_call("grep", pattern="x", glob=["data/raw/*.csv"]), True),
                (tool_call("search", includePatterns=["**/*.R", "!data/raw/**"]), False)):
            with self.subTest(event=event):
                self.assertRefused("posit-assistant", event, refused)

    def test_similar_names_outside_the_raw_folder(self):
        self.check_commands("codex", False,
            "cat data/raw_summary.csv", "ls data/rawness", "cat metadata/raw.tsv")

    def test_wildcards_and_braces_are_expanded(self):
        self.check_commands("claude-code", True,
            "cat data/*/speakers.csv", "head data/r[a]w/*", "ls data/*", "cat {data,x}/raw/speakers.csv")
        self.assertRefused("claude-code", shell("cat analysis/*.R README.{md,txt}"), False)
        self.assertIn("Write out the paths", self.assertRefused("claude-code", shell("cat " + "{a,b}" * 9)))
        configure(self.root, personal_data=False)
        self.check_commands("claude-code", True,
            "rm data/r?w/speakers.csv", "rm data/{raw,x}/speakers.csv", "chmod u+w data/*/*")

    def test_existence_tests(self):
        self.check_commands("claude-code", False,
            "test -f data/raw/speakers.csv && echo moved", "[ -e data/raw/speakers.csv ] || echo missing",
            "[[ -s data/raw/speakers.csv ]]")
        self.check_commands("claude-code", True,
            "test -f data/raw/speakers.csv && cat data/raw/speakers.csv",
            "test \"$(head -1 data/raw/speakers.csv)\" = id", "[ -f `cat data/raw/speakers.csv` ]")

    def test_grep_patterns_are_not_files(self):
        self.check_commands("claude-code", False,
            "git status --short | grep -i 'data/raw' || echo none", "git ls-files | grep -c data/raw",
            "grep -v data/raw README.md", "grep -A 3 -n data/raw README.md")
        self.check_commands("claude-code", True,
            "grep -fdata/raw/speakers.csv README.md", "grep x data/raw/speakers.csv", "grep -e x data/raw/speakers.csv",
            "grep -f data/raw/speakers.csv README.md", "grep -A 3 x data/raw/speakers.csv",
            "grep data/raw data/raw/speakers.csv", "git status | grep data/raw | xargs cat",
            "grep -ie data/raw README.md data/raw/speakers.csv")

    def test_output_that_reaches_other_commands(self):
        self.check_commands("claude-code", False,
            "mkdir -p data/raw && git status | grep x", "chmod a-w data/raw/speakers.csv; ls | wc -l",
            "git check-ignore -v data/raw/speakers.csv && git status --short | grep -c x || echo none",
            "(cd analysis && ls) | wc -l; echo data/raw/")
        self.check_commands("claude-code", True,
            "{ true; echo data/raw/speakers.csv; } | xargs cat", "echo data/raw/speakers.csv `true`",
            "x=$(git check-ignore data/raw/speakers.csv); cat $x", "cat <(echo data/raw/speakers.csv)",
            "echo data/raw/speakers.csv |& xargs cat")

    def test_shell_keywords_and_hashes_do_not_hide_programs(self):
        configure(self.root, personal_data=False)
        self.check_commands("claude-code", True,
            "true x#; rm data/raw/speakers.csv", "echo a#b; mv data/raw/speakers.csv x",
            "ls # comment\nrm data/raw/speakers.csv", "if true; then rm data/raw/speakers.csv; fi",
            "{ rm data/raw/speakers.csv; }",
            "! rm data/raw/speakers.csv", "while true; do rm data/raw/speakers.csv; done",
            "if false; then true; else mv data/raw/speakers.csv x; fi")

    def test_raw_data_can_be_made_read_only(self):
        write(self.root / "export.csv", "id\n")
        for personal in (True, False):
            configure(self.root, personal_data=personal)
            self.check_commands("claude-code", False,
                "chmod a-w data/raw/speakers.csv", "chmod -R go-w data/raw",
                "mv -n export.csv data/raw/ && chmod -w data/raw/export.csv")
            self.check_commands("claude-code", True,
                "chmod a+w data/raw/speakers.csv", "chmod 444 data/raw/speakers.csv",
                "chmod a-w,u+w data/raw/speakers.csv", "chmod --reference=x data/raw/speakers.csv",
                "chmod -w data/raw/speakers.csv x data/raw/new.csv; rm data/raw/speakers.csv",
                "chmod a-w `rm data/raw/speakers.csv`", "chmod a-w data/raw/speakers.csv $X",
                "chmod a-w --reference=x data/raw/speakers.csv")

    def test_recursive_commands_above_personal_raw_data(self):
        self.check_commands("claude-code", False,
            "grep -rn x analysis R", "grep -r --exclude-dir=raw x .", "ls -R analysis", "ls data",
            "grep -r x . --exclude-dir=raw", "echo `date`",
            "find analysis -name '*.R'", "tree analysis", "rg x", "rg --files", "git grep x",
            "git ls-files", "cd analysis && grep -r x .")
        for command in ("grep -rn x .", "grep -r x", "grep -R x data", "grep -r -e x . analysis", "egrep -r x .",
                        "grep -r --exclude-dir=data/raw x .", "grep -r x *", "ls -R", "ls -laR data", "find .",
                        "find -L . -name '*.csv'", "find", "tree", "rg -uu x", "rg --no-ignore x .",
                        f"grep -r x {self.root}", "cd analysis && grep -r x .."):
            self.assertIn("add --exclude-dir=raw to grep", self.assertRefused("claude-code", shell(command)))
        configure(self.root, personal_data=False)
        self.assertRefused("claude-code", shell("grep -rn x ."), False)

    def test_quoted_documents_are_checked_as_text(self):
        script = "python3 - <<'EOF'{}\nprint(\"the researcher's {}\")\nEOF\n"
        for tail in ("", " 2>&1 | tail -3", " | tail -3 && git status"):
            self.assertRefused("claude-code", shell(script.format(tail, "table")), False)
            self.assertIn("change files with the editing tool",
                          self.assertRefused("claude-code", shell(script.format(tail, "data/raw/speakers.csv"))))
        self.assertRefused("claude-code", shell("cat <<-'EOF'\n\tit's\n\tEOF\n"), False)
        two = "cat >> notes.md <<'EOF'\nthe lab's {}\nEOF\npython3 - <<'EOF'\nprint(\"it's {}\")\nEOF\ngrep -c x a"
        self.assertRefused("claude-code", shell(two.format("data/raw/", "done")), False)
        self.assertIn("editing tool", self.assertRefused("claude-code", shell(two.format("x", "data/raw/"))))
        remove = "rm data/raw/speakers.csv"
        for personal in (True, False):
            configure(self.root, personal_data=personal)
            self.check_commands("claude-code", True,
                f"cat <<<'x'\n{remove}\nx", f"cat <<'EO'F\nEOF\n{remove}\nEO",
                f"echo 'a <<\"EOF\" b'\n{remove}\nEOF", f"echo # <<'EOF'\n{remove}\nEOF",
                f"echo # x\n{remove}", f"echo a#b\n{remove}", f"cat <<'EOF' \\\n; {remove}\nEOF",
                f"cat <<'EOF'\nx\nEOF\n{remove}", "cat <<'EOF' > data/raw/speakers.csv\nx\nEOF",
                f"cat <<'EOF' > a\nx\nEOF\n{remove}\ncat <<'EOF' > b\ny\nEOF",
                f"echo 'x\ncat <<'EOF'\n{remove}\nEOF")

    def test_session_purposes_are_literal_text(self):
        purpose = tool_command("ai_log") + ' purpose "moved the export into data/raw/" --session s1'
        self.assertRefused("claude-code", shell(purpose), False)
        self.check_commands("claude-code", True,
            purpose.replace("moved", "$(cat data/raw/speakers.csv)"), purpose + " > data/raw/new.csv",
            purpose.replace("tools/", ""), purpose.replace("purpose", "add"))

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
        self.assertRefused("posit-assistant", tool_call("edit", path="tools/hook.R"))
        patch = "*** Begin Patch\n*** Update File: tools/config.json\n@@\n-true\n+false\n*** End Patch\n"
        self.assertRefused("codex", tool_call("apply_patch", command=patch))
        for command in ("sed -i '' 's/true/false/' tools/config.json", "echo '{}' > tools/config.json",
                        "rm tools/hook.R", "cd tools && mv config.json old.json"):
            self.assertRefused("claude-code", shell(command))

    def test_tools_still_run(self):
        for command in (tool_command("check_project") + " --all > output/check.txt",
                        tool_command("ai_log") + " disclosure", "cat tools/config.json"):
            self.assertRefused("claude-code", shell(command), False)
        self.assertRefused("claude-code", tool_call("Read", file_path=str(self.root / "tools" / "config.json")), False)


class GitTest(HookCase):

    def test_commands_that_discard_or_rewrite_work_are_refused(self):
        for command in ("git push --force origin main", "git push -f", "git push origin +main",
                        "git push origin :old", "git reset --hard HEAD~1", "git clean -fdx", "git rebase main",
                        "git commit --amend -m x", "git checkout -- analysis/01.R", "git checkout .",
                        "git restore analysis/01.R", "git branch -D old", "git stash drop",
                        "cd analysis && git reset --hard", "git -C ../other reset --hard",
                        "GIT_EDITOR=true git rebase -i HEAD~2", "git checkout README.md",
                        "git checkout HEAD README.md", "git checkout READ*.md", "cd analysis && git checkout ../README.md",
                        "git switch --discard-changes main", "git switch -f main"):
            self.assertIn("they run it themselves", self.assertRefused("claude-code", shell(command)))

    def test_ordinary_git_commands_run(self):
        for command in ("git status", "git push origin main", "git restore --staged analysis/01.R",
                        "git log --oneline", "git diff", "git branch -d merged", "git commit -m 'drop reset --hard'",
                        "git checkout main", "git checkout -b paper", "git switch main", "git switch -c paper",
                        "git checkout main 2>/dev/null", "git checkout main &>/dev/null || git checkout -b main",
                        "git checkout --orphan output"):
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

    def test_a_commit_on_a_continued_line_is_still_checked(self):
        self.stage("data/formants.csv", "name\nAnna\n")
        for command, reason in (("git status && \\\n  git commit -m x", "as a separate command"),
                                ("git commit -m Title \\\n  -m Body", "personal data")):
            done = self.commit(command)
            self.assertEqual(done.returncode, 2)
            self.assertIn(reason, done.stderr)

    def test_literal_messages_still_check_the_index(self):
        messages = ('git commit -q -m "Import" -m "Keep data/raw/ private" -m "n < 10"',
                    'git commit --message="Document data/raw/"',
                    "git commit -q -F - <<'EOF'\nKeep the researcher's data/raw/ private\nEOF\n")
        for command in messages:
            self.assertEqual(self.commit(command).returncode, 0, command)
        document = """git commit -m "$(cat <<'EOF'\nKeep the researcher's data/raw/ private\n\n- `x` {a,b}\nEOF\n)\""""
        self.assertEqual(self.commit(document.replace("- `x` {a,b}", "- x")).returncode, 0)
        self.assertEqual(self.commit(document.replace("data/raw/", "raw")).returncode, 0)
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

    def test_blank_header_outside_data(self):
        for suffix, line, sep in (("csv", "", ","), ("csv", "  ", ","), ("tsv", "\t", "\t")):
            name = f"output/results.{suffix}"
            self.stage(name, f"{line}\nid{sep}email\n1{sep}sample@example.org\n")
            self.assertIn("header", self.assertRefused("codex", shell("git commit -m results")))
            self.stage(name, CLEAN.replace(",", sep))

    def test_commit_with_paths(self):
        self.stage("output/results.csv", CLEAN)
        write(self.root / "output/results.csv", "id,email\n")
        self.assertEqual(self.commit().returncode, 0)
        for option in ("", "-- ", "--only ", "--include ", "--pathspec-from-file="):
            self.assertRefused("codex", shell("git commit -m results " + option + "output/results.csv"))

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
        run([self.root / "tools" / "ai_log", "purpose", "formant table", "--session", "s9"], self.env)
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
        run([self.root / "tools" / "ai_log", "purpose", "data cleaning", "--session", "s4"], self.env)
        self.assertEqual(self.stop("codex", "s4").stdout, "")

    def test_does_not_ask_when_nothing_changed(self):
        git(self.root, self.env, "add", "-A")
        git(self.root, self.env, "commit", "-q", "-m", "Set up the project")
        self.assertEqual(self.stop("claude-code", "s5").stdout, "")


class BrokenInputTest(unittest.TestCase):
    def test_input_that_is_not_json(self):
        root, env = project(self)
        done = run([root / "tools" / "hook", "codex"], env, cwd=root, stdin="not json")
        self.assertEqual(done.returncode, 1)
        self.assertIn("not JSON", done.stderr)

    def test_conflicting_privacy_settings_block_the_tool(self):
        root, env = project(self)
        for first, last in (("true", "false"), ("false", "true")):
            write(root / "tools/config.json", '{"raw":"data/raw","personal_data":%s,"personal_data":%s}' % (first, last))
            done = hook(root, env, "codex", shell("cat data/raw/speakers.csv"))
            self.assertEqual(done.returncode, 2)
            self.assertIn("Repeated key in config.json", done.stderr)

    def test_a_missing_or_broken_config(self):
        root, env = project(self)
        write(root / "tools" / "config.json", "{")
        done = hook(root, env, "claude-code", shell("git status"))
        self.assertEqual(done.returncode, 2)
        self.assertIn("config.json is not valid JSON", done.stderr)
        (root / "tools" / "config.json").unlink()
        missing = hook(root, env, "claude-code", shell("ls"))
        self.assertEqual(missing.returncode, 2)
        self.assertIn("config.json is missing", missing.stderr)

    def test_an_unknown_tool_name(self):
        root, env = project(self)
        done = run([root / "tools" / "hook", "cursor"], env, cwd=root, stdin="{}")
        self.assertEqual(done.returncode, 1)
        self.assertIn("Usage", done.stderr)


if __name__ == "__main__":
    unittest.main()
