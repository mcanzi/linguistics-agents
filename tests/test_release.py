"""The release files name the version of the skill that new_project writes into each project."""
import ast
import json
import re
import shutil
import unittest
from urllib.parse import unquote

from tests.helpers import PLUGIN, SKILL, environment, folder, git, project, run, snapshot

REPOSITORY = SKILL.parents[1]
ICON = REPOSITORY / ".claude-plugin/icon.png"
REFUSED = (r"(?i:install|download|\b(npm|npx|pnpm|yarn|pipx?|uvx?|conda|mamba|brew|apt|renv|rig)\b|settings\.json"
           r"|\.mcp\.json|\.env\b|credential|\bhooks?\b|agents\.md|claude\.md|copilot-instructions|~/\.|sessionstart"
           r"|pretooluse|--allowedtools|&#|<https?://)|\$[A-Z_{(]")


def prose(code):
    return re.sub(r"^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?(?:^ {0,3}\1[ \t]*$|\Z)", "", code, flags=re.M | re.S)


def local_links(path, code):
    for link in re.findall(r"\]\(([^ )]+)\)", prose(code)):
        if not link.startswith(("https://", "http://", "mailto:")):
            name, _, anchor = link.partition("#")
            yield (path.parent / unquote(name) if name else path), unquote(anchor)


class ReleaseTest(unittest.TestCase):
    def test_hermes_hook_declarations(self):
        manifest = (PLUGIN / "plugin.yaml").read_text()
        self.assertIn("provides_hooks:", manifest)
        self.assertCountEqual(re.findall(r"^  - (.*)$", manifest, re.M), ["pre_llm_call", "pre_tool_call"])

    def test_python_is_confined_to_tests_and_the_hermes_adapter(self):
        for folder in (REPOSITORY, SKILL, REPOSITORY / "guidance"):
            files = folder.glob("*.py") if folder == REPOSITORY else folder.rglob("*.py")
            self.assertEqual(list(files), [PLUGIN / "__init__.py"] if folder == SKILL else [])

    def test_python_imports_are_used(self):
        for path in [*(REPOSITORY / "tests").glob("*.py"), PLUGIN / "__init__.py"]:
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            used = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    for item in node.names:
                        self.assertIn(item.asname or item.name.split(".")[0], used, f"{path}:{node.lineno}")

    def test_guidance_has_all_guides_without_project_tools(self):
        base = folder(self)
        target = base / "guidance"
        command = [REPOSITORY / "build_guidance.R", target, "--icon", ICON]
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
        for edition, name in ((REPOSITORY, SKILL.name), (target, plugin["name"])):
            readme = (edition / "README.md").read_text(encoding="utf-8")
            badge = (f"[![Release](https://img.shields.io/github/v/release/mcanzi/{name})]"
                     f"(https://github.com/mcanzi/{name}/releases/latest)")
            self.assertEqual(readme.count(badge), 1)
        self.assertEqual(plugin["name"], "linguistics-research")
        skill = target / "skills" / plugin["name"]
        index = skill / "SKILL.md"
        guides = {skill / "references" / p.name for p in (SKILL / "references").glob("*.md") if p.name != "setup.md"}
        self.assertEqual({link for link, _ in local_links(index, index.read_text(encoding="utf-8"))}, guides)
        expected = guides | {index, target / "README.md", target / "LICENSE",
                             target / ".claude-plugin/plugin.json", target / logo}
        self.assertEqual(set(files), {p.relative_to(target).as_posix() for p in expected})
        for path in target.rglob("*.md"):
            content = path.read_text(encoding="utf-8")
            self.assertNotRegex(content, r"tools/|assets/|scripts/|\.py\b|study\.json|\{\{")
            self.assertNotRegex(content, r"(?i)icon\.|\.(png|jpe?g|gif|webp|svg|tiff?|bmp|ico|woff2?|ttf|otf)\b")
            self.assertNotRegex(content, REFUSED, path)
            for link, _ in local_links(path, content):
                self.assertTrue(link.is_file() and target in link.resolve().parents, link)
        self.assertNotRegex(files[".claude-plugin/plugin.json"].decode("utf-8"), REFUSED)
        self.assertNotEqual(run(command, env).returncode, 0)
        self.assertEqual(snapshot(target), files)

    def test_inventory_checks_both_editions(self):
        base = folder(self)
        target = base / "guidance"
        env = environment(base)
        done = run([REPOSITORY / "build_guidance.R", target, "--icon", ICON], env)
        self.assertEqual(done.returncode, 0, done.stderr)
        command = [REPOSITORY / "inventory.R", "--check", "--guidance", target]
        clean = run(command, env)
        self.assertEqual(clean.returncode, 0, clean.stderr + clean.stdout)
        skill = target / "skills/linguistics-research"
        index = skill / "SKILL.md"
        guide = skill / "references/data.md"
        for path, old, new, problem in (
            (index, "## Daily work", "## Other", "Daily work"),
            (index, "[files and checks](references/data.md)", "Data", "data.md"),
            (guide, "# Data", "# Data\n[Link](#missing-section)\n\n```r\n# Missing section\n```", "missing-section"),
            (guide, "# Data", "# Changed", "data.md"),
        ):
            with self.subTest(problem=problem):
                original = path.read_text(encoding="utf-8")
                path.write_text(original.replace(old, new, 1), encoding="utf-8")
                broken = run(command, env)
                path.write_text(original, encoding="utf-8")
                self.assertEqual(broken.returncode, 1, broken.stderr)
                self.assertIn(problem, broken.stdout)

    def source_copy(self):
        base = folder(self)
        copy = base / "repository"
        for name in ("build_guidance.R", "inventory.R", "README.md", "LICENSE", ".claude-plugin/plugin.json",
                     ICON.relative_to(REPOSITORY)):
            (copy / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(REPOSITORY / name, copy / name)
        shutil.copytree(REPOSITORY / "guidance", copy / "guidance")
        skill = copy / SKILL.relative_to(REPOSITORY)
        shutil.copytree(SKILL, skill)
        return base, copy, skill

    def test_inventory_checks_links_in_test_scenarios(self):
        base, copy, _ = self.source_copy()
        env = environment(base)
        git(copy, env, "init")
        (copy / "tests").mkdir()
        (copy / "tests/scenarios.md").write_text("[Test](absent.md)", encoding="utf-8")
        done = run([copy / "inventory.R", "--check"], env, cwd=copy)
        self.assertIn("absent.md", done.stdout)
        self.assertEqual(done.returncode, 1)

    def test_guidance_refuses_a_guide_without_a_heading_it_leaves_out(self):
        base, copy, skill = self.source_copy()
        guide = skill / "references" / "forced_alignment.md"
        text = guide.read_text(encoding="utf-8")
        guide.write_text(text.replace("## Installing the aligner", "## Setting up the aligner"), encoding="utf-8")
        target = base / "guidance"
        done = run([copy / "build_guidance.R", target, "--icon", ICON], environment(base))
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
            done = run([REPOSITORY / "build_guidance.R", target, "--icon", icon], env)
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
        self.assertIn(f"version: {version}", (PLUGIN / "plugin.yaml").read_text().splitlines())
        self.assertIn(f'version: "{version}"', citation.splitlines())
        self.assertEqual(news, f"# linguistics-agents {version}")


if __name__ == "__main__":
    unittest.main()
