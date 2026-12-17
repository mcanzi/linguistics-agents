"""Identify analysis languages and check the recorded package versions."""
import json
import re
from pathlib import Path

from common import ProjectError

LOCKS = ("renv.lock", "uv.lock", "requirements.txt", "poetry.lock", "environment.yml")
DOCUMENTS = {".qmd", ".rmd", ".ipynb"}


def languages(root, names):
    used = set()
    for name in names:
        if name.startswith(("tools/", "renv/", ".venv/")):
            continue
        kind = Path(name).suffix.lower()
        if kind in (".r", ".py"):
            used.add("r" if kind == ".r" else "python")
        elif kind in DOCUMENTS:
            text = (root / name).read_text(encoding="utf-8")
            if kind == ".ipynb":
                try:
                    metadata = json.loads(text).get("metadata", {})
                    language = metadata.get("language_info", {}).get("name") or metadata.get("kernelspec", {}).get(
                        "language", "python")
                    used.add(language.lower())
                except (ValueError, AttributeError):
                    raise ProjectError(f"Check the notebook metadata in {name}.")
            else:
                used.update(re.findall(r"^\s*(?:`{3,}|~{3,})\s*\{\s*(python|r)\b", text.lower(), re.M))
    return used


def pinned(path):
    if not path.is_file():
        return False
    text = path.read_text(encoding="utf-8")
    if path.name == "renv.lock":
        try:
            lock = json.loads(text)
            return bool(lock["R"]["Version"]) and all(pkg.get("Version") for pkg in lock["Packages"].values())
        except (ValueError, KeyError, TypeError, AttributeError):
            return False
    if path.name in ("uv.lock", "poetry.lock"):
        packages = re.split(r"^\[\[package\]\]", text, flags=re.M)[1:]
        return bool(packages) and all(re.search(r'^version\s*=\s*"[^"]+"', pkg, re.M) for pkg in packages)
    if path.name == "environment.yml":
        entries = re.findall(r"^\s*-\s+([^#\n]+)", text.partition("dependencies:")[2], re.M)
        return bool(entries) and all(re.fullmatch(r"[\w.-]+={1,2}[\w.+!-]+(?:=[\w.-]+)?", x.strip()) for x in entries)
    entries = [line.partition("#")[0].strip() for line in text.splitlines()]
    return any(entries) and all(re.fullmatch(r"[\w.\[\],-]+==[\w.+!-]+(?:\s*;.+)?", line)
                                for line in entries if line)


def dependencies(root, names, study=False):
    used = languages(root, names)
    found = []
    if "r" in used and ((study and "renv.lock" not in names) or not pinned(root / "renv.lock")):
        found.append("R code but no renv.lock with versions. Run renv::snapshot() and include the lock file.")
    if "python" in used:
        if study:
            if not {"uv.lock", "pyproject.toml"}.issubset(names) or not pinned(root / "uv.lock"):
                found.append("Include pyproject.toml and a pinned uv.lock in files.")
        elif not any(pinned(root / name) for name in LOCKS[1:]):
            found.append("Python code needs pinned versions. Create uv.lock or pin each requirement with ==.")
    return found
