"""Read the study plan and compare independent runs without replacing reference results."""
import csv
import hashlib
import json
import math
from itertools import zip_longest
from pathlib import Path

from common import DECISIONS, DICTIONARY, ROOT, ProjectError, inside
from evidence import REGISTER, validate_claims

PLAN = "study.json"
DOCUMENTATION = ("README.md", PLAN, DECISIONS.as_posix(), DICTIONARY.as_posix())


def study_files(plan):
    return set(DOCUMENTATION).union(plan["files"], plan["inputs"], (r["path"] for r in plan["results"].values()))


def distinct(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ProjectError(f"Repeated key in {PLAN}: {key}")
        result[key] = value
    return result


def checksum(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def local(name, root=ROOT):
    if not isinstance(name, str) or not name or "\x00" in name or "\\" in name or ":" in name:
        raise ProjectError("Use relative file names with forward slashes.")
    path = root / name
    if (Path(name).is_absolute() or path.relative_to(root).as_posix() != name or
            ".." in path.parts or ".git" in path.parts or path.resolve() != path or path == root):
        raise ProjectError(f"Use a regular project file without links: {name}")
    return path


def strings(value):
    return isinstance(value, list) and value and all(isinstance(x, str) and x.strip() for x in value)


def read_plan(config, root=ROOT):
    try:
        plan = json.loads(local(PLAN, root).read_text(encoding="utf-8"), object_pairs_hook=distinct)
    except ValueError as error:
        raise ProjectError(f"Fix {PLAN}: {error}")
    if not isinstance(plan, dict) or not strings(plan.get("files")):
        raise ProjectError(f"{PLAN} needs a list of source files under files.")
    for key in ("inputs", "steps", "results"):
        if not isinstance(plan.get(key), dict) or not plan[key]:
            raise ProjectError(f"{PLAN} needs a nonempty object for {key}.")
    for step, command in plan["steps"].items():
        if not step.strip() or not strings(command):
            raise ProjectError(f"Step {step} needs a command and its arguments as a list.")
    for name, info in plan["inputs"].items():
        if not isinstance(info, dict) or not all(isinstance(info.get(k), str) and info[k].strip()
                                                for k in ("source", "version", "sha256")):
            raise ProjectError(f"{name} needs a source, version or collection date, and sha256.")
        local(name, root)
    paths = list(plan["files"])
    for key, result in plan["results"].items():
        if (not key.strip() or not isinstance(result, dict) or not isinstance(result.get("step"), str)
                or result["step"] not in plan["steps"] or not result.get("path")):
            raise ProjectError(f"Result {key} needs a file path and a step from {PLAN}.")
        path = local(result["path"], root)
        if "atol" in result:
            tolerance = result["atol"]
            if (path.suffix != ".csv" or type(tolerance) not in (int, float)
                    or not math.isfinite(tolerance) or tolerance < 0):
                raise ProjectError(f"{key} needs a finite nonnegative absolute tolerance for a CSV.")
        paths.append(result["path"])
    for name in paths:
        if inside(local(name, root), root / config["raw"]):
            raise ProjectError("Raw files belong only in inputs.")
    paths.extend(plan["inputs"])
    if len(set(p.casefold() for p in paths)) != len(paths):
        raise ProjectError("Give each file exactly one role in study.json.")
    if "hypotheses" in plan:
        ids = plan["hypotheses"]
        if (not strings(ids) or any(x.strip() != x for x in ids) or len(set(ids)) != len(ids)
                or REGISTER not in plan["files"]):
            raise ProjectError(f"List unique hypothesis IDs in hypotheses and include {REGISTER} in files.")
    validate_claims(plan)
    return plan


def matches(left, right, tolerance):
    if left == right:
        return True
    try:
        a, b = float(left), float(right)
    except ValueError:
        return False
    return math.isfinite(a) and math.isfinite(b) and abs(a - b) <= tolerance


def difference(reference, actual, result):
    if not actual.stat().st_size:
        return "empty output"
    if "atol" not in result:
        return "" if checksum(actual) == checksum(reference) else "different contents"
    with reference.open(encoding="utf-8", newline="") as old, actual.open(encoding="utf-8", newline="") as new:
        rows = zip_longest(csv.reader(old), csv.reader(new))
        for index, (before, after) in enumerate(rows, 1):
            if before is None or after is None or len(before) != len(after):
                return f"shape changed at row {index}"
            for column, (left, right) in enumerate(zip(before, after), 1):
                if left != right and (index == 1 or not matches(left, right, result["atol"])):
                    return f"row {index}, column {column} differs"
    return ""
