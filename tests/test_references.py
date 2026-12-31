"""The reference checks run as researchers run it, against a local resolver that answers like doi.org."""
import http.server
import json
import threading
import unittest

from tests.helpers import project, run, write

CSL = "application/vnd.citationstyles.csl+json"


def record(title, year, **more):
    return json.dumps({"title": title, "issued": {"date-parts": [[year, 5]]}, **more}).encode()


class Resolver(http.server.BaseHTTPRequestHandler):
    """Answers each path with the next answer in its list, and the last one again once the list is used up."""

    def do_GET(self):
        self.server.asked.append((self.path, self.headers["Accept"]))
        answers = self.server.answers[self.path]
        status, body, headers = answers.pop(0) if len(answers) > 1 else answers[0]
        self.send_response(status)
        for key, value in headers.items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        """Keeps the test output free of request lines."""


class ReferencesTest(unittest.TestCase):
    def setUp(self):
        self.root, self.env = project(self)
        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Resolver)
        self.server.answers, self.server.asked = {}, []
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        self.url = f"http://127.0.0.1:{self.server.server_address[1]}/"

    def answer(self, doi, *answers):
        self.server.answers[f"/{doi}"] = list(answers)

    def check(self, *args):
        return run([self.root / "tools/references", "--resolver", self.url, *args], self.env, cwd=self.root)

    def test_entries_are_compared_with_their_records(self):
        self.answer("10.1000/MATCH", (200, record("Über die ToBI-Konventionen", 2020), {}))
        self.answer("10.1000/title", (200, record("Vowel reduction in Italian", 2019), {}))
        self.answer("10.1000/year", (200, record("Final devoicing", 2017), {}))
        self.answer("10.1000/gone", (404, b"", {}))
        self.answer("10.1000/none", (406, b"", {}))
        self.answer("10.1000/html", (200, b"<html><body>Landing page</body></html>", {}))
        self.answer("10.1000/busy", (429, b"", {"Retry-After": "0"}), (200, record("Busy servers", 2021), {}))
        write(self.root / "paper/references.bib", r"""
@string{jml = "Journal of Memory and Language"}
@comment{Notes with an @ sign: max@example.org}
@article{match, title = {{\"U}ber die {ToBI}-Konventionen}, journal = jml, year = 2020,
  url = {https://doi.org/10.1000/MATCH}}
@article{again, title = "{\"U}ber die " # {{ToBI}-Konventionen}, year = {2020}, doi = {10.1000/match}}
@article{title, title = {Vowel reduction in Spanish}, year = {2019}, doi = {10.1000/title}}
@article{year, title = {Final devoicing}, year = {2018}, doi = {doi:10.1000/year}}
@article{gone, title = {Missing}, doi = {10.1000/gone}}
@article{none, title = {No metadata}, doi = {10.1000/none}}
@article{html, title = {Landing}, doi = {10.1000/html}}
@article(busy, title = {Busy servers}, year = 2021, doi = {10.1000/busy})
@article{bad, title = {Broken}, doi = {not a doi}}
@book{nodoi, title = {Pro Git}, year = 2014}
""")
        done = self.check()
        self.assertEqual(done.returncode, 1, done.stderr)
        problems, unchecked = done.stdout.split("Could not check:")
        self.assertIn('title (10.1000/title): the title differs. Entry: "Vowel reduction in Spanish"', problems)
        self.assertIn("year (10.1000/year): the year differs. Entry: 2018. DOI record: 2017", problems)
        self.assertIn("gone (10.1000/gone): DOI not found", problems)
        self.assertIn('bad: "not a doi" is not a DOI', problems)
        self.assertIn("none (10.1000/none): its agency gives no CSL JSON", unchecked)
        self.assertIn("html (10.1000/html): the answer is not CSL JSON", unchecked)
        self.assertIn("Without a DOI, to check against the publisher's page:\n- nodoi", unchecked)
        for key in ("match", "again", "busy"):
            self.assertNotIn(f"- {key} ", done.stdout)
        paths = [path for path, _ in self.server.asked]
        self.assertEqual(paths.count("/10.1000/MATCH") + paths.count("/10.1000/match"), 1)
        self.assertEqual(paths.count("/10.1000/busy"), 2)
        self.assertEqual({accept for _, accept in self.server.asked}, {CSL})

    def test_only_the_doi_path_is_sent(self):
        for suffix in ("a", "b%23c", "d%3Fe"):
            self.answer("10.1000/" + suffix, (200, record("Test", 2022), {}))
        write(self.root / "paper/references.bib", """
@article{a, title={Test}, url={https://doi.org/10.1000/a?private=example#extra}}
@article{b, title={Test}, doi={https://dx.doi.org/10.1000/b%23c#example}}
@article{d, title={Test}, doi={10.1000/d?e}}
""")
        done = self.check()
        self.assertEqual([path for path, _ in self.server.asked], ["/10.1000/a", "/10.1000/b%23c", "/10.1000/d%3Fe"])
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_csl_json_and_subtitles(self):
        self.answer("10.1000/sub", (200, record("Prosody", 2022, subtitle=["A corpus study"]), {}))
        write(self.root / "paper/references.json", "\ufeff" + json.dumps([
            {"id": "sub", "DOI": "10.1000/sub", "title": "Prosody: A corpus study", "issued": {"date-parts": [[2022]]}},
            {"id": "book", "title": "Pro Git"}]))
        done = self.check("paper/references.json")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("Every DOI matches its record.", done.stdout)
        self.assertIn("- book", done.stdout)

    def test_unreachable_resolver(self):
        write(self.root / "paper/references.bib", "@article{a, title = {A}, doi = {10.1000/a}}")
        done = run([self.root / "tools/references", "--resolver", "http://127.0.0.1:1/"], self.env,
                   cwd=self.root)
        self.assertEqual(done.returncode, 1)
        self.assertIn("a (10.1000/a): doi.org could not be reached (", done.stdout)
        self.assertIn("), twice", done.stdout)

    def test_files_that_cannot_be_read(self):
        missing = self.check()
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("No .bib file in paper/", missing.stderr)
        write(self.root / "paper/references.yaml", "- id: a\n")
        self.assertIn("not a .bib or CSL JSON file", self.check("paper/references.yaml").stderr)
        write(self.root / "paper/references.bib", "@article{a, title = {Open {brace}\n")
        self.assertIn("line 1 is not closed", self.check().stderr)
        write(self.root / "paper/references.bib", "@article{a, title = }")
        self.assertIn("a field value is missing", self.check().stderr)
        write(self.root / "paper/references.bib", "")
        empty = self.check()
        self.assertEqual(empty.returncode, 0, empty.stderr)
        self.assertIn("No references", empty.stdout)
        self.assertEqual(self.server.asked, [])


if __name__ == "__main__":
    unittest.main()
