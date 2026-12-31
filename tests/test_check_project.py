import os
import stat
import unittest

from tests.helpers import configure, folder, git, project, run, write


class CheckProjectTest(unittest.TestCase):
    def setUp(self):
        self.root, self.env = project(self)

    def check(self, *args):
        return run([self.root / "tools" / "check_project", *args], self.env, cwd=self.root)

    @unittest.skipIf(os.name == "nt", "creating symbolic links can require administrator rights")
    def test_linked_table_cannot_pass_as_a_staged_header(self):
        path = self.root / "table.csv"
        path.symlink_to(write(self.root.parent / "private", "email\n"))
        git(self.root, self.env, "add", "table.csv")
        for args in ((), ("--all",)):
            done = self.check(*args)
            self.assertIn("link", done.stderr)
            self.assertNotIn("email", done.stdout)

    def test_staged_raw_files_in_other_letter_case(self):
        configure(self.root, raw="DATA/RAW")
        write(self.root / "data/raw/input.txt", "private")
        git(self.root, self.env, "add", "-f", "data/raw/input.txt")
        self.assertIn("is raw data", self.check().stdout)

    def test_semicolon_headers_with_commas(self):
        for header, refused in (("id,email,Time; seconds", True), ("id;email;Time, seconds, mean, SD", True),
                                ("id;email;Time, seconds", True), ('id;email;"Time, seconds"', True),
                                ('id,value,"note; optional"', False), ('id;value;"Time, seconds"', False)):
            with self.subTest(header=header):
                write(self.root / "table.csv", header + "\n")
                git(self.root, self.env, "add", "table.csv")
                done = self.check()
                self.assertEqual(done.returncode, int(refused), done.stdout + done.stderr)
                if refused:
                    self.assertIn("email", done.stdout + done.stderr)

    def test_staged_bytes(self):
        table = write(self.root / "table.csv", "email\n")
        git(self.root, self.env, "add", "table.csv")
        write(table, "duration\n")
        done = self.check()
        self.assertIn("(email)", done.stdout)

    def test_unreadable_table_formats_require_review(self):
        names = ("survey.XLSX", "survey.xls", "survey.parquet")
        for name in names:
            write(self.root / name, "")
        git(self.root, self.env, "add", *names)
        for reviewed, status in (([], 1), (["survey.*"], 0)):
            configure(self.root, reviewed=reviewed)
            for args in ((), ("--all",)):
                done = self.check(*args)
                self.assertEqual(done.returncode, status, done.stdout + done.stderr)
                if not reviewed:
                    for name in names:
                        self.assertIn(name, done.stdout)
                    self.assertIn("reviewed", done.stdout)

    def test_reviewed_names_with_special_characters(self):
        write(self.root / "output/f1+f2^(a).csv", "name\n")
        for reviewed, status in ((["output/f1*.CSV"], 1), (["output/f1+f2^(a).csv"], 0), (["output/f1+*"], 0)):
            configure(self.root, reviewed=reviewed)
            self.assertEqual(self.check("--all").returncode, status, reviewed)

    def test_header_with_an_unnamed_index_or_another_encoding(self):
        table = write(self.root / "output/table.csv", ',speaker,""\n0,S01,1\n')
        done = self.check("--all")
        self.assertEqual(done.returncode, 0, done.stderr)
        write(table, ",email,\n")
        self.assertIn("(email)", self.check("--all").stdout)
        table.write_bytes("größe\n1\n".encode("latin-1"))
        self.assertIn("Save table.csv as UTF-8", self.check("--all").stderr)

    @unittest.skipIf(os.name == "nt", "creating symbolic links can require administrator rights")
    def test_a_table_that_replaces_a_link(self):
        table = self.root / "table.csv"
        table.symlink_to("other.csv")
        git(self.root, self.env, "add", "-A")
        git(self.root, self.env, "commit", "-qm", "Link")
        table.unlink()
        write(table, "email\n")
        git(self.root, self.env, "add", "-A")
        self.assertIn("(email)", self.check().stdout)

    def test_a_submodule(self):
        source = folder(self)
        git(source, self.env, "init", "-q")
        git(source, self.env, "commit", "-q", "--allow-empty", "-m", "Start")
        git(self.root, self.env, "-c", "protocol.file.allow=always", "submodule", "--quiet", "add", str(source), "lib")
        done = self.check()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_notebooks_and_requirements(self):
        for name, code in [("paper.qmd", "```{python}\n1\n```"), ("a.ipynb", '{"metadata":{"kernelspec":{"language":"python"}}}')]:
            path = write(self.root / name, code)
            for requirement in ("", "numpy", "numpy>=2", "numpy==2.*"):
                write(self.root / "requirements.txt", requirement)
                done = self.check("--all")
                self.assertIn("pinned", done.stdout)
            for requirement in ("numpy==2.1.0", "numpy == 2.1.0"):
                write(self.root / "requirements.txt", requirement)
                self.assertEqual(self.check("--all").returncode, 0)
            path.unlink()

    def test_missing_and_stale_columns(self):
        write(self.root / "data/a.csv", "speaker,duration\n")
        write(self.root / "data/data-dict.yaml", "tables:\n  - name: a\n    columns:\n      - name: speaker\n      - name: word\n")
        done = self.check("--all")
        self.assertIn("missing: duration", done.stdout)
        self.assertIn("extra: word", done.stdout)

    def test_staged_dictionary_must_still_cover_existing_data(self):
        write(self.root / "data/table.csv", "speaker\nS01\n")
        git(self.root, self.env, "add", "data/table.csv")
        git(self.root, self.env, "commit", "-qm", "Dataset")
        git(self.root, self.env, "add", "data/data-dict.yaml")
        self.assertIn("table.csv is not described", self.check().stdout)

    def test_long_table_header(self):
        write(self.root / "data/long.csv", "x" * 65537)
        done = self.check("--all")
        self.assertIn("header longer", done.stderr)
        self.assertNotIn("Traceback", done.stderr)

    def test_invalid_project_settings(self):
        for key, value in (("personal_data", 0), ("reviewed", "table.csv"), ("max_file_mb", "many")):
            configure(self.root, **{key: value})
            done = self.check("--all")
            self.assertIn(key, done.stderr)
            self.assertNotIn("Traceback", done.stderr)
            configure(self.root, personal_data=True, reviewed=[], max_file_mb=50)

    def test_a_new_project_has_no_problems(self):
        done = self.check("--all")
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "No problems found."), done.stderr)

    def test_all_checks_files_that_are_not_staged(self):
        write(self.root / "data" / "vot.csv", "speaker,vot_ms\n")
        self.assertEqual(self.check().returncode, 0)
        done = self.check("--all")
        self.assertEqual(done.returncode, 1)
        self.assertIn("- data/vot.csv is not described", done.stdout)

    def test_raw_data_ignored_by_git_are_not_reported(self):
        write(self.root / "data" / "raw" / "s01.wav", "RIFF")
        self.assertEqual(self.check("--all").returncode, 0)

    def test_tables_named_by_path_from_the_data_folder_count_as_described(self):
        configure(self.root, reviewed=["data/vot.parquet"])
        write(self.root / "data" / "vot.parquet", "PAR1")
        write(self.root / "data" / "data-dict.yaml", "$version: 0.1.0\ntables:\n  - name: stops\n    source:\n"
              "      parquet: vot.parquet\n    columns: []\n")
        self.assertEqual(self.check("--all").returncode, 0)
        write(self.root / "data" / "data-dict.yaml", "$version: 0.1.0\ntables:\n  - name: stops\n    source:\n"
              "      parquet: old_vot.parquet\n    columns: []\n")
        self.assertEqual(self.check("--all").returncode, 1)

    def test_the_example_in_the_comments_describes_no_table(self):
        write(self.root / "data" / "formants.csv", "speaker,f1_hz\n")
        done = self.check("--all")
        self.assertEqual(done.returncode, 1)
        self.assertIn("- data/formants.csv is not described", done.stdout)
        dictionary = self.root / "data" / "data-dict.yaml"
        text = dictionary.read_text(encoding="utf-8")
        dictionary.write_text(text.replace("tables: []", "tables:\n  - name: formants  # one row per token\n"
                                           "    columns:\n      - name: speaker\n        type: string\n        examples: [S01]\n      - name: f1_hz\n        type: number\n        examples: [310]", 1), encoding="utf-8")
        self.assertEqual(self.check("--all").returncode, 0)

    @unittest.skipIf(os.name == "nt", "the stand-in validator is a shell script")
    def test_the_data_dict_validator_runs_when_installed(self):
        bin_folder = folder(self)
        validator = write(bin_folder / "data-dict", "#!/bin/sh\necho 'error[S01]: tables must be a list'\nexit 1\n")
        validator.chmod(validator.stat().st_mode | stat.S_IEXEC)
        env = dict(self.env, PATH=f"{bin_folder}{os.pathsep}{self.env['PATH']}")
        git(self.root, self.env, "add", "data/data-dict.yaml")
        done = run([self.root / "tools" / "check_project"], env, cwd=self.root)
        self.assertEqual(done.returncode, 1)
        self.assertIn("tables must be a list", done.stdout)

    def test_outside_a_git_repository_gives_a_plain_error(self):
        (self.root / ".git").rename(self.root / "not-git")
        done = run([self.root / "tools" / "check_project"], dict(self.env, GIT_CEILING_DIRECTORIES=str(
            self.root.parent)), cwd=self.root)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("git failed", done.stderr)


if __name__ == "__main__":
    unittest.main()
