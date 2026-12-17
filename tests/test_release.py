"""The release files name the version of the skill that new_project.py writes into each project."""
import json
import unittest

from inventory import local_links
from tests.helpers import SKILL, environment, folder, project, run, snapshot

REPOSITORY = SKILL.parents[1]


class ReleaseTest(unittest.TestCase):
    def test_guidance_has_all_guides_without_project_tools(self):
        base = folder(self)
        target = base / "guidance"
        icon = REPOSITORY / ".claude-plugin/icon.jpg"
        command = [REPOSITORY / "build_guidance.py", target, "--icon", icon]
        env = environment(base)
        done = run(command, env)
        self.assertEqual(done.returncode, 0, done.stderr)
        files = snapshot(target)
        plugin = json.loads(files[".claude-plugin/plugin.json"])
        logo = icon.relative_to(REPOSITORY)
        self.assertEqual(plugin["icon"], f"./{logo.as_posix()}")
        self.assertEqual(files[logo.as_posix()], icon.read_bytes())
        self.assertEqual(plugin["privacyPolicyUrl"], plugin["repository"] + "#privacy-policy")
        self.assertIn(b"## Privacy policy", files["README.md"])
        self.assertEqual(plugin["name"], "linguistics-research")
        skill = target / "skills" / plugin["name"]
        index = skill / "SKILL.md"
        guides = {skill / "references" / p.name for p in (SKILL / "references").glob("*.md")}
        self.assertEqual(set(local_links(index, index.read_text(encoding="utf-8"))), guides)
        expected = guides | {index, target / "README.md", target / "LICENSE",
                             target / ".claude-plugin/plugin.json", target / logo}
        self.assertEqual(set(files), {p.relative_to(target).as_posix() for p in expected})
        for path in target.rglob("*.md"):
            content = path.read_text(encoding="utf-8")
            self.assertNotRegex(content, r"tools/|assets/|scripts/|\.py\b|study\.json|\{\{")
            self.assertNotRegex(content, r"(?i)icon\.|\.(png|jpe?g|gif|webp|svg|tiff?|bmp|ico|woff2?|ttf|otf)\b")
            for link in local_links(path, content):
                self.assertTrue(link.is_file() and target in link.resolve().parents, link)
        self.assertNotEqual(run(command, env).returncode, 0)
        self.assertEqual(snapshot(target), files)

    def test_guidance_refuses_an_icon_of_another_format_or_a_missing_one(self):
        base = folder(self)
        env = environment(base)
        png = base / "icon.png"
        png.write_bytes(b"not a jpeg")
        for icon in (png, base / "missing.jpg"):
            target = base / icon.stem
            done = run([REPOSITORY / "build_guidance.py", target, "--icon", icon], env)
            self.assertNotEqual(done.returncode, 0)
            self.assertIn(icon.name, done.stderr)
            self.assertFalse(target.exists())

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
