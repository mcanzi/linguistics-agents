"""Compare delimited headers to the block style of the supplied data dictionary."""
import csv
import re

from common import DICTIONARY, ProjectError, local

HEADER_LIMIT = 65536
TABLES = {".csv": ",", ".tsv": "\t"}


def header(path):
    with path.open(encoding="utf-8-sig", newline="") as table:
        line = table.readline(HEADER_LIMIT + 1)
        if len(line) > HEADER_LIMIT:
            raise ProjectError(f"{path.name} has a header longer than {HEADER_LIMIT} characters.")
        if not line.strip():
            raise ProjectError(f"Put the header of {path.name} on the first line.")
        separator = TABLES[path.suffix.lower()]
        if separator == "," and "," not in line and ";" in line:
            separator = ";"
        try:
            return next(csv.reader([line], delimiter=separator, strict=True))
        except csv.Error:
            raise ProjectError(f"Check the header of {path.name}.")


def tables(root):
    path = local(DICTIONARY.as_posix(), root)
    if not path.is_file():
        return {}
    result = {}
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"( *)-\s+name:\s*(.+)", line)
        if match:
            depth = len(match[1])
            name = match[2].split(" #")[0].strip().strip("\"'")
            if current is None or depth <= level:
                level = depth
                current = []
                result[name] = current
            else:
                current.append(name)
        elif current is not None:
            source = re.match(r"\s+(?:parquet|csv|tsv|path|source):\s+([^#]+)", line)
            if source:
                result[source[1].strip().strip("\"'").removeprefix("./")] = current
    return result


def compare(name, fields, dictionary):
    relative = name.removeprefix("data/")
    keys = [name, relative]
    if "/" not in relative:
        keys.append(relative.rsplit(".", 1)[0])
    columns = next((dictionary[key] for key in keys if key in dictionary), None)
    if columns is None:
        return [f"{name} is not described in {DICTIONARY}: add a table for it with its columns."]
    if fields is None:
        return []
    found = []
    if not fields or any(not x.strip() for x in fields) or len(set(fields)) != len(fields):
        found.append(f"{name} needs a nonempty header with unique column names.")
    for label, difference in (("missing", set(fields) - set(columns)), ("extra", set(columns) - set(fields))):
        if difference:
            found.append(f"{name} columns in {DICTIONARY}, {label}: {', '.join(sorted(difference))}")
    return found
