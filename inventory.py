"""Audit the distributed source files and local documentation links."""
import argparse
import ast
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def local_links(path, code):
    for link in re.findall(r"\]\(([^ )]+)\)", code):
        if not link.startswith(("https://", "http://", "mailto:", "#")):
            yield path.parent / link.partition("#")[0]


def inventory():
    listing = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=ROOT,
                             capture_output=True, check=True, encoding="utf-8").stdout
    blocks = {}
    for name in sorted(set(listing.split("\0")) - {""}):
        path = ROOT / name
        if path.suffix not in (".md", ".py", ".R", ".qmd", ".praat") or not path.is_file():
            continue
        code = path.read_text(encoding="utf-8")
        if path.suffix in (".md", ".qmd"):
            for target in local_links(path, code):
                if not target.exists():
                    yield f"{name} links to missing {target}"
        if path.suffix == ".md":
            continue
        if path.suffix == ".py":
            tree = ast.parse(code, filename=name)
            used = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    for item in node.names:
                        if (item.asname or item.name.split(".")[0]) not in used:
                            yield f"{name}:{node.lineno} unused import {item.name}"
        if name.startswith("tests/"):
            continue
        in_chunk = path.suffix != ".qmd"
        lines = []
        for number, line in enumerate(code.splitlines(), 1):
            if path.suffix == ".qmd" and line.startswith("```"):
                in_chunk = line.startswith("```{")
                lines.clear()
                continue
            if not in_chunk or not line.strip():
                lines.clear()
                continue
            lines.append(line.strip())
            if len(lines) < 3:
                continue
            block = tuple(lines)
            lines.pop(0)
            location = f"{name}:{number - 2}"
            if block in blocks:
                yield f"Repeated code at {blocks[block]} and {location}"
            else:
                blocks[block] = location


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="exit with status 1 when problems are found")
    options = parser.parse_args()
    issues = list(inventory())
    print("\n".join(issues) or "No repeated blocks, unused imports or broken local links.")
    raise SystemExit(int(options.check and bool(issues)))
