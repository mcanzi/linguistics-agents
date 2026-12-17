"""Reconcile registered hypotheses and compare declared manuscript passages with result tables."""
import math
import re
from datetime import date

from common import DECISIONS, ProjectError, records

REGISTER = "preregistration.csv"
FIELDS = ("hypothesis_id", "registration", "registered_on", "prediction", "outcome", "analysis",
          "result_id", "deviation", "decision_date")
VALUE = re.compile(r"\{([^{}:]+)(?::(\.\d{1,2}f))?\}")


def validate_claims(plan):
    """Preview checks the links without reading the data or manuscript."""
    if "claims" not in plan:
        return
    claims = plan["claims"]
    if not isinstance(claims, dict) or not claims:
        raise ProjectError("Give each manuscript claim an ID in claims.")
    for key, link in claims.items():
        if not key.strip() or not isinstance(link, dict):
            raise ProjectError("Each claim needs an ID and a link to its results.")
        for field, endings in (("paper", (".md", ".txt")), ("result", (".csv",))):
            target = link.get(field)
            if (not isinstance(target, str) or target not in plan["results"]
                    or not plan["results"][target]["path"].lower().endswith(endings)):
                raise ProjectError(f"Claim {key} needs a {field} result ID for {' or '.join(endings)}.")
        where = link.get("where")
        text = link.get("text")
        if not isinstance(where, dict) or not all(isinstance(v, str) for v in where.values()):
            raise ProjectError(f"Claim {key} needs column names and text values in where.")
        context = VALUE.sub("", text).strip() if isinstance(text, str) else ""
        if not context or not VALUE.search(text) or re.search(r"[{}]", context):
            raise ProjectError(f"Claim {key} needs context and a numeric field such as {{estimate:.2f}} in text.")


def registration(plan, root, decisions):
    if REGISTER not in plan["files"]:
        return []
    issues = []
    seen = set()
    for row in records(root / REGISTER, FIELDS):
        row = {k: v.strip() for k, v in row.items()}
        key = row["hypothesis_id"]
        if key in seen:
            issues.append(f"Repeated hypothesis ID in {REGISTER}: {key}")
        seen.add(key)
        changed = row["deviation"].lower() != "none"
        optional = "result_id" if changed else "decision_date"
        for field in FIELDS:
            if field != optional and not row[field]:
                issues.append(f"{REGISTER} needs {field} for hypothesis {key}.")
        result = row["result_id"]
        if result and result not in plan["results"]:
            issues.append(f"{key} refers to unknown result {result}.")
        try:
            registered = date.fromisoformat(row["registered_on"])
            if changed and date.fromisoformat(row["decision_date"]) < registered:
                issues.append(f"{key} has a decision before registration.")
        except ValueError:
            issues.append(f"Check the registration and decision dates for {key} in {REGISTER}.")
        if changed:
            token = re.compile(r"(?<![\w.-])" + re.escape(key) + r"(?![\w.-])")
            if not any(row["decision_date"] in line and token.search(line) for line in decisions.splitlines()):
                issues.append(f"Record the date and hypothesis {key} together in {DECISIONS}.")
        elif row["decision_date"]:
            issues.append(f"{key} has a decision date but no deviation. Check {REGISTER}.")
    if not seen:
        issues.append(f"{REGISTER} has no hypotheses.")
    if "hypotheses" in plan:
        expected = set(plan["hypotheses"])
        issues.extend(f"Missing hypothesis in {REGISTER}: {key}" for key in sorted(expected - seen))
        issues.extend(f"Unknown hypothesis in {REGISTER}: {key}" for key in sorted(seen - expected))
    return issues


def passage(link, path):
    """Select exactly one row. Only named numeric fields and fixed decimal places are supported."""
    where = link["where"]
    text = link["text"]
    columns = set(where).union(match[1] for match in VALUE.finditer(text))
    selected = None
    for row in records(path, columns):
        if all(row[k] == v for k, v in where.items()):
            if selected is not None:
                raise ProjectError(f"Multiple matching rows in {path.name}.")
            selected = row
    if selected is None:
        raise ProjectError(f"No matching row in {path.name}.")

    def number(match):
        value = selected[match[1]].strip()
        problem = f"Expected a finite number in {path.name}, column {match[1]}."
        try:
            numeric = float(value)
        except ValueError:
            raise ProjectError(problem) from None
        if not math.isfinite(numeric):
            raise ProjectError(problem)
        return format(numeric, match[2]) if match[2] else value

    return " ".join(VALUE.sub(number, text).split())


def manuscript(plan, root):
    issues = []
    papers = {}
    for key, link in plan.get("claims", {}).items():
        paper = plan["results"][link["paper"]]["path"]
        source = plan["results"][link["result"]]["path"]
        if paper not in papers:
            papers[paper] = " ".join((root / paper).read_text(encoding="utf-8-sig").split())
        try:
            expected = passage(link, root / source)
        except ProjectError as error:
            issues.append(f"Claim {key}: {error}")
            continue
        pattern = r"(?<![\w.+−-])(?<!\d,)" + re.escape(expected) + r"(?![\w%]|[.,]\d)"
        if len(re.findall(pattern, papers[paper])) != 1:
            issues.append(f"Claim {key}: expected one matching passage in {paper} from {source}.")
    return issues
