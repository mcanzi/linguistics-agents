"""The release files name the version of the skill that new_project.py writes into each project."""
import json
import shutil
import unittest

from inventory import local_links
from tests.helpers import SKILL, environment, folder, project, run, snapshot

REPOSITORY = SKILL.parents[1]
ICON = REPOSITORY / ".claude-plugin/icon.png"
REFUSED = (r"(?i:install|download|\b(npm|npx|pnpm|yarn|pipx?|uvx?|conda|mamba|brew|apt|renv|rig)\b|settings\.json"
           r"|\.mcp\.json|\.env\b|credential|\bhooks?\b|agents\.md|claude\.md|copilot-instructions|~/\.|sessionstart"
           r"|pretooluse|--allowedtools|&#|<https?://)|\$[A-Z_{(]")


class ReleaseTest(unittest.TestCase):
    def test_guidance_has_all_guides_without_project_tools(self):
        base = folder(self)
        target = base / "guidance"
        command = [REPOSITORY / "build_guidance.py", target, "--icon", ICON]
        env = environment(base)
        done = run(command, env)
        self.assertEqual(done.returncode, 0, done.stderr)
        files = snapshot(target)
        plugin = json.loads(files[".claude-plugin/plugin.json"])
        logo = ICON.relative_to(REPOSITORY)
        self.assertEqual(plugin["icon"], f"./{logo.as_posix()}")
        self.assertEqual(files[logo.as_posix()], ICON.read_bytes())
        self.assertEqual(plugin["privacyPolicyUrl"], plugin["repository"] + "#privacy-policy")
        self.assertIn(b"## Privacy policy", files["README.md"])
        self.assertEqual(plugin["name"], "linguistics-research")
        skill = target / "skills" / plugin["name"]
        index = skill / "SKILL.md"
        guides = {skill / "references" / p.name for p in (SKILL / "references").glob("*.md") if p.name != "setup.md"}
        self.assertEqual(set(local_links(index, index.read_text(encoding="utf-8"))), guides)
        expected = guides | {index, target / "README.md", target / "LICENSE",
                             target / ".claude-plugin/plugin.json", target / logo}
        self.assertEqual(set(files), {p.relative_to(target).as_posix() for p in expected})
        for path in target.rglob("*.md"):
            content = path.read_text(encoding="utf-8")
            self.assertNotRegex(content, r"tools/|assets/|scripts/|\.py\b|study\.json|\{\{")
            self.assertNotRegex(content, r"(?i)icon\.|\.(png|jpe?g|gif|webp|svg|tiff?|bmp|ico|woff2?|ttf|otf)\b")
            self.assertNotRegex(content, REFUSED, path)
            for link in local_links(path, content):
                self.assertTrue(link.is_file() and target in link.resolve().parents, link)
        self.assertNotRegex(files[".claude-plugin/plugin.json"].decode("utf-8"), REFUSED)
        self.assertNotEqual(run(command, env).returncode, 0)
        self.assertEqual(snapshot(target), files)

    def test_guidance_refuses_a_guide_without_a_heading_it_leaves_out(self):
        base = folder(self)
        copy = base / "repository"
        for name in ("build_guidance.py", "README.md", "LICENSE", ".claude-plugin/plugin.json"):
            (copy / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPOSITORY / name, copy / name)
        shutil.copytree(REPOSITORY / "guidance", copy / "guidance")
        skill = copy / SKILL.relative_to(REPOSITORY)
        shutil.copytree(SKILL / "references", skill / "references")
        shutil.copyfile(SKILL / "SKILL.md", skill / "SKILL.md")
        guide = skill / "references" / "phonetics.md"
        text = guide.read_text(encoding="utf-8")
        guide.write_text(text.replace("### Installing the aligner", "### Setting up the aligner"), encoding="utf-8")
        target = base / "guidance"
        done = run([copy / "build_guidance.py", target, "--icon", ICON], environment(base))
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("Installing the aligner", done.stderr)
        self.assertFalse(target.exists())

    def test_guidance_refuses_an_icon_of_another_format_or_a_missing_one(self):
        base = folder(self)
        env = environment(base)
        jpeg = base / "icon.jpg"
        jpeg.write_bytes(b"not a png")
        for icon in (jpeg, base / "missing.png"):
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
