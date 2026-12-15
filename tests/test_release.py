"""The release files name the version of the skill that new_project.py writes into each project."""
import json
import unittest

from tests.helpers import SKILL, project

REPOSITORY = SKILL.parents[1]


class ReleaseTest(unittest.TestCase):
    def test_every_file_names_the_skill_version(self):
        root, _ = project(self)
        version = json.loads((root / "tools" / "config.json").read_text(encoding="utf-8"))["skill_version"]
        plugin = json.loads((REPOSITORY / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        citation = (REPOSITORY / "CITATION.cff").read_text(encoding="utf-8")
        news = (REPOSITORY / "NEWS.md").read_text(encoding="utf-8").splitlines()[0]
        self.assertRegex(version, r"^\d+\.\d+\.\d+$")
        self.assertEqual(plugin["version"], version)
        self.assertIn(f'version: "{version}"', citation.splitlines())
        self.assertEqual(news, f"# linguistics-agents {version}")


if __name__ == "__main__":
    unittest.main()
