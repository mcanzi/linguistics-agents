import json
import os
import time
import unittest
from concurrent.futures import ThreadPoolExecutor

from tests.helpers import project, run, without_language, write

HEADER = "date,tool,tool_version,model,skill_version,session,purpose\n"


class AiLogTest(unittest.TestCase):
    def setUp(self):
        self.root, self.env = project(self)

    def log(self, *args):
        return run([self.root / "tools" / "ai_log", *args], self.env, cwd=self.root)

    @staticmethod
    def expire(lock):
        old = time.time() - 120
        os.utime(lock, (old, old))

    def table(self):
        return (self.root / "ai_usage.csv").read_text(encoding="utf-8")

    def test_concurrent_sessions_are_all_recorded(self):
        self.concurrent_sessions()

    def test_concurrent_sessions_can_recover_one_stale_lock(self):
        lock = self.root / ".ai_usage.csv.lock"
        lock.mkdir()
        self.expire(lock)
        self.concurrent_sessions()
        self.assertFalse(lock.exists())

    def concurrent_sessions(self):
        def add(number):
            return self.log("add", "--tool", "chat", "--model", "test", "--purpose", f"study {number}")

        with ThreadPoolExecutor(max_workers=5) as pool:
            for done in pool.map(add, range(10)):
                self.assertEqual(done.returncode, 0, done.stderr)
        purposes = [line.rsplit(",", 1)[1] for line in self.table().splitlines()[1:]]
        self.assertCountEqual(purposes, [f"study {i}" for i in range(10)])

    def test_a_lock_left_by_a_stopped_program(self):
        lock = self.root / ".ai_usage.csv.lock"
        lock.mkdir()
        add = ("add", "--tool", "chat", "--model", "test", "--purpose", "coding")
        self.assertIn("Cannot lock", self.log(*add).stderr)
        self.expire(lock)
        self.assertEqual(self.log(*add).returncode, 0)
        self.assertFalse(lock.exists())

    def test_stale_lock_must_be_an_empty_directory(self):
        lock = self.root / ".ai_usage.csv.lock"
        note = write(lock / "unrelated", "keep")
        self.expire(lock)
        done = self.log("add", "--tool", "chat", "--model", "test", "--purpose", "coding")
        self.assertNotEqual(done.returncode, 0)
        self.assertEqual(note.read_text(), "keep")
        self.assertEqual(self.table(), HEADER)

    def test_a_regular_file_is_not_a_stale_lock(self):
        lock = write(self.root / ".ai_usage.csv.lock", "keep")
        self.expire(lock)
        self.assertNotEqual(self.log("add", "--tool", "chat", "--model", "test", "--purpose", "coding").returncode, 0)
        self.assertEqual(lock.read_text(), "keep")

    def test_invalid_purpose_options_do_not_change_the_latest_row(self):
        self.log("add", "--tool", "chat", "--model", "test", "--purpose", "coding")
        before = self.table()
        for args in (("--help",), ("--session",), ("test", "--session", ""), ("test", "--session", " ")):
            with self.subTest(args=args):
                self.assertNotEqual(self.log("purpose", *args).returncode, 0)
                self.assertEqual(self.table(), before)

    def test_disclosure_groups_exact_fields_and_model_sets(self):
        write(self.root / "ai_usage.csv", HEADER +
              "2026-12-14,Chat,1.2,3,,a,first\n2026-12-14,Chat,1,2.3,,b,second\n"
              "2026-12-14,Chat,1,X; Y,,c,third\n2026-12-14,Chat,1,Y; X,,d,fourth\n")
        self.assertEqual(self.log("disclosure").stdout.splitlines(), [
            "Chat 1.2 with 3, on 2026-12-14, for first.",
            "Chat 1 with 2.3, on 2026-12-14, for second.",
            "Chat 1 with X and Y, on 2026-12-14, for third; fourth.",
        ])

    def test_letters_without_a_language_setting(self):
        self.env = without_language(self.env)
        for purpose in ("Prüfung", "глоссы"):
            self.assertEqual(self.log("add", "--tool", "chat", "--model", "test", "--purpose", purpose).stderr, "")
        self.assertIn(",,Prüfung\n", self.table())
        self.assertTrue(self.table().endswith(",,глоссы\n"))

    def test_read_only_log_stays_unchanged(self):
        path = self.root / "ai_usage.csv"
        path.chmod(0o400)
        done = self.log("add", "--tool", "chat", "--model", "model", "--purpose", "review")
        self.assertIn("read-only", done.stderr)
        self.assertEqual(self.table(), HEADER)

    def test_purpose_goes_to_the_named_or_the_latest_session(self):
        write(self.root / "ai_usage.csv", HEADER + "2026-12-14,Codex,0.177.4,gpt-6.3,0.1.0,a,\n"
              "2026-12-15,Claude.ai,,Claude Opus 5.5,0.1.0,,plots\n")
        self.assertEqual(self.log("purpose", "model fitting", "--session", "a").returncode, 0)
        self.assertIn(",a,model fitting\n", self.table())
        self.log("purpose", "plotting code")
        self.assertTrue(self.table().endswith(",,plotting code\n"))
        done = self.log("purpose", "x", "--session", "missing")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("No session missing", done.stderr)

    def test_purpose_updates_the_last_matching_session(self):
        write(self.root / "ai_usage.csv", HEADER + "2026-12-14,Codex,,model,,a,first\n"
              "2026-12-15,Codex,,model,,a,\n")
        done = self.log("purpose", "latest", "--session", "a")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue(self.table().endswith(",a,first\n2026-12-15,Codex,,model,,a,latest\n"))

    def test_add_records_a_chat_session(self):
        self.log("add", "--tool", "Claude.ai", "--model", "Claude Opus 5.5", "--purpose", "glossing help",
                 "--date", "2026-12-15")
        version = json.loads((self.root / "tools/config.json").read_text(encoding="utf-8"))["skill_version"]
        self.assertTrue(self.table().endswith(f"2026-12-15,Claude.ai,,Claude Opus 5.5,{version},,glossing help\n"))

    def test_disclosure_lists_each_tool_version_and_model(self):
        write(self.root / "ai_usage.csv", HEADER +
              "2026-12-14,Codex,0.177.4,gpt-6.3,0.1.0,a,data cleaning\n"
              "2026-12-16,Codex,0.177.4,gpt-6.3,0.1.0,b,not recorded\n"
              "2026-12-16,Codex,0.177.4,gpt-6.3,0.1.0,c,data cleaning\n"
              "2026-12-15,Claude Code,2.1.347,claude-opus-5-5; claude-haiku-5-5,0.1.0,d,\n")
        self.assertEqual(self.log("disclosure").stdout.splitlines(), [
            "Codex 0.177.4 with gpt-6.3, on 2 days between 2026-12-14 and 2026-12-16, for data cleaning.",
            "Claude Code 2.1.347 with claude-opus-5-5 and claude-haiku-5-5, on 2026-12-15.",
        ])
        write(self.root / "ai_usage.csv", HEADER)
        self.assertIn("no sessions yet", self.log("disclosure").stdout)

    def test_do_not_rewrite_damaged_or_extended_logs(self):
        for text in ("", HEADER + "2026-12-14,Codex,,model,,a,cleaning\x00more text\n",
                     HEADER.rstrip() + ",notes\n", HEADER + "date,tool\n",
                     HEADER + "date,tool,version,model,skill,id,purpose,extra\n",
                     HEADER + '2026-12-14,Codex,,model,,a,"unfinished\n',
                     HEADER + '2026-12-14,Codex,,model,,a,"cleaning"extra\n'):
            write(self.root / "ai_usage.csv", text)
            done = self.log("add", "--tool", "chat", "--model", "test", "--purpose", "coding")
            self.assertNotEqual(done.returncode, 0)
            self.assertEqual(self.table(), text)

    def test_recording_a_session_preserves_quoted_fields_and_literal_na(self):
        purpose = 'reviewed "vowels",\nincluding ä'
        first = self.log("add", "--tool", "NA", "--model", "001", "--purpose", purpose)
        self.assertEqual(first.returncode, 0, first.stderr)
        original = self.table()
        self.assertIn(',NA,,001,', original)
        self.assertIn(',"reviewed ""vowels"",\nincluding ä"\n', original)
        second = self.log("add", "--tool", "chat", "--model", "test", "--purpose", "coding")
        self.assertEqual(second.returncode, 0, second.stderr)
        self.assertTrue(self.table().startswith(original))
        self.assertTrue(self.table().endswith(",,coding\n"))

    def test_invalid_log_options(self):
        for args in (("disclosure", "--extra"), ("purpose", "test", "--session", "a", "--session", "b"),
                     ("add", "--tool", "", "--model", "test", "--purpose", "coding"),
                     ("add", "--tool-version", "2.1", "--model", "test", "--purpose", "coding")):
            before = self.table()
            self.assertNotEqual(self.log(*args).returncode, 0, args)
            self.assertEqual(self.table(), before)

    def test_dates_are_written_as_year_month_and_day(self):
        chat = ("add", "--tool", "chat", "--model", "test", "--purpose", "plots", "--date")
        for date in ("yesterday", "14.12.2026", "2026-02-30", "2026-2-3", "2026-12-14 noon"):
            done = self.log(*chat, date)
            self.assertNotEqual(done.returncode, 0, date)
            self.assertIn("YYYY-MM-DD", done.stderr)
        self.assertEqual(self.table(), HEADER)
        self.assertEqual(self.log(*chat, "2026-12-14").returncode, 0)
        self.assertIn("2026-12-14,chat", self.table())

    def test_blank_purpose_cannot_erase_an_existing_one(self):
        self.log("add", "--tool", "chat", "--model", "test", "--purpose", "coding")
        before = self.table()
        self.assertNotEqual(self.log("purpose", " ").returncode, 0)
        self.assertEqual(self.table(), before)

    def test_a_log_without_its_columns_gives_a_plain_error(self):
        write(self.root / "ai_usage.csv", "date,tool\n2026-12-15,Codex\n")
        done = self.log("disclosure")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("lacks the columns", done.stderr)


if __name__ == "__main__":
    unittest.main()
