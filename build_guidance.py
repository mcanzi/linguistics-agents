"""Build the guidance repository in a new directory without changing either working copy."""
import argparse
import json
from pathlib import Path
from re import DOTALL, MULTILINE, escape, sub, subn
from shutil import copyfile

ROOT = Path(__file__).resolve().parent
LEFT_OUT = {
    "setup.md": None,
    "project.md": ("## AGENTS.md",),
    "transparency.md": ("### Transcript folders",),
    "reproducibility.md": ("### R packages with renv", "### Python packages with uv"),
    "data.md": ("### Installing data-dict",),
    "phonetics.md": ("### Installing the aligner",),
}


def section(path, heading):
    text = path.read_text(encoding="utf-8")
    return text.split(f"\n## {heading}\n", 1)[1].split("\n## ", 1)[0].strip()


def without(text, heading, level):
    """The text without each part from the heading to the next heading of that level or higher, and their number."""
    return subn(rf"^{escape(heading)}\n.*?(?=^#{{1,{level}}} |\Z)", "", text, flags=MULTILINE | DOTALL)


def shared(source):
    """The guide without its project tools sections and the parts in LEFT_OUT, which the plugin directory refuses,
    with every web link in [text](target) form."""
    text, _ = without(source.read_text(encoding="utf-8"), "### With project tools", 2)
    for heading in LEFT_OUT.get(source.name, ()):
        text, count = without(text, heading, len(heading.partition(" ")[0]))
        if count != 1:
            raise ValueError(f"{source.name} needs exactly one heading {heading!r} to leave out")
    return sub(r"<(https?://[^\s<>]+)>", r"[\1](\1)", text).rstrip() + "\n"


def build(destination, icon):
    manifest = Path(".claude-plugin/plugin.json")
    original = json.loads((ROOT / manifest).read_text(encoding="utf-8"))
    plugin = {key: original[key] for key in ("icon", "name", "version", "license", "author", "keywords")}
    plugin["name"] = name = "linguistics-research"
    full = ROOT / "skills" / original["name"]
    skill = Path("skills") / name
    repository = f"https://github.com/mcanzi/{name}"
    description = ("Guide linguists through study design, annotation, phonetics, statistics, reproducibility "
                   "and manuscript review. Use for research questions, data handling and analytic decisions.")
    plugin.update(repository=repository, homepage=repository, description=description,
                  privacyPolicyUrl=f"{repository}#privacy-policy")
    guides = section(full / "SKILL.md", "Daily work")
    instructions = (ROOT / "guidance/instructions.md.in").read_text(encoding="utf-8")
    overview = (ROOT / "guidance/overview.md.in").read_text(encoding="utf-8")
    files = {
        manifest: json.dumps(plugin, indent=2, ensure_ascii=False) + "\n",
        Path("README.md"): overview.replace("{{editions}}", section(ROOT / "README.md", "Choosing an edition")),
        skill / "SKILL.md": f"""---
name: {name}
description: {description}
license: {plugin['license']}
metadata:
  version: "{plugin['version']}"
  repository: {repository}
---

""" + instructions.replace("{{guides}}", guides),
    }
    for source in (full / "references").glob("*.md"):
        if LEFT_OUT.get(source.name, ()) is not None:
            files[skill / "references" / source.name] = shared(source)
    if icon.suffix.lower() != Path(plugin["icon"]).suffix:
        raise ValueError(f"{icon} must be a {Path(plugin['icon']).suffix} file like {plugin['icon']}")
    if not icon.is_file():
        raise ValueError(f"{icon} does not exist")
    destination.mkdir()
    copyfile(ROOT / "LICENSE", destination / "LICENSE")
    (destination / manifest.parent).mkdir()
    copyfile(icon, destination / plugin["icon"])
    for path, content in files.items():
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--icon", type=Path, required=True, help="the guidance edition JPEG")
    args = parser.parse_args()
    try:
        build(args.destination, args.icon)
    except (OSError, ValueError) as error:
        parser.error(str(error))
