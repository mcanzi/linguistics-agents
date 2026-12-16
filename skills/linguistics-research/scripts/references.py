"""Check the references in a paper against their DOI records.

    python3 tools/references.py
    python3 tools/references.py paper/references.bib

It reads BibTeX files, by default every *.bib file in paper/, and CSL JSON bibliographies (.json). For each DOI it
asks doi.org for the record that the registration agency (Crossref, DataCite or mEDRA) keeps, and compares its
title and year with the entry. Only the DOIs leave this computer. Entries without a DOI are listed, since they
have to be checked by hand against the publisher's page.
"""
import argparse
import html
import http.client
import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from common import ROOT, ProjectError, entry, field, from_json, local

RESOLVER = "https://doi.org/"
ACCEPT = "application/vnd.citationstyles.csl+json"
AGENT = "linguistics-agents references.py (https://github.com/mcanzi/linguistics-agents)"
LIMIT = 1024 * 1024
TIMEOUT = 20
PAUSE = 1
LONGEST_PAUSE = 30
SKIPPED = {"string", "comment", "preamble"}
START = re.compile(r"@\s*(\w+)\s*([{(])")
FIELD = re.compile(r"[\s,]*([\w:.+-]+)\s*=\s*")
BARE = re.compile(r"[\w:.+-]+")
JOIN = re.compile(r"\s*#\s*")
DOI = re.compile(r"10\.\d{4,9}/\S+")
RESOLVED = re.compile(r"https?://(?:dx\.)?doi\.org/", re.I)
DOI_PREFIX = re.compile(rf"^(?:{RESOLVED.pattern}|doi:\s*)", re.I)
YEAR = re.compile(r"\d{4}")
ACCENT = re.compile(r"\\(?:[`'^\"~=.]|[uvHtcdbkr](?![A-Za-z]))")
LETTER = re.compile(r"\\(ss|ae|AE|oe|OE|aa|AA|o|O|l|L|i|j)(?![A-Za-z])")
LETTERS = {"ss": "ß", "ae": "æ", "AE": "Æ", "oe": "œ", "OE": "Œ", "aa": "å", "AA": "Å", "o": "ø", "O": "Ø",
           "l": "ł", "L": "Ł", "i": "i", "j": "j"}
COMMAND = re.compile(r"\\[A-Za-z]+\*?")
TAG = re.compile(r"<[^>]+>")


def line_of(text, index):
    return text.count("\n", 0, index) + 1


def closing(text, start, where):
    """The index of the bracket that closes the one at start. Braces inside are counted, so a title such as
    {The {ToBI} system} ends at its last brace."""
    opener, depth = text[start], 0
    for index in range(start + 1, len(text)):
        char = text[index]
        if char == "{":
            depth += 1
        elif char == "}":
            if depth == 0 and opener == "{":
                return index
            depth -= 1
        elif char == opener == '"' and depth == 0:
            return index
        elif char == ")" and opener == "(" and depth == 0:
            return index
    raise ProjectError(f"{where}: a bracket or quote at line {line_of(text, start)} is not closed.")


def value(body, position, where):
    """A field value in braces, in quotes or as a bare word, and the parts joined to it with #. A word is kept as
    it is written, since @string macros are not expanded."""
    parts = []
    while True:
        char = body[position:position + 1]
        if char in ('{', '"'):
            end = closing(body, position, where)
            parts.append(body[position + 1:end])
            position = end + 1
        else:
            word = BARE.match(body, position)
            if not word:
                raise ProjectError(f"{where}: a field value is missing.")
            parts.append(word[0])
            position = word.end()
        joined = JOIN.match(body, position)
        if not joined:
            return "".join(parts), position
        position = joined.end()


def bibtex(text, name):
    """The entries of a BibTeX file, each with its key and its fields, the field names in lower case."""
    entries, position = [], 0
    while True:
        start = text.find("@", position)
        if start < 0:
            return entries
        match = START.match(text, start)
        if not match:
            position = start + 1
            continue
        end = closing(text, match.end() - 1, name)
        position = end + 1
        if match[1].lower() in SKIPPED:
            continue
        body = text[match.end():end]
        key, comma, rest = body.partition(",")
        where = f"{name}, entry {key.strip() or 'without a key'} at line {line_of(text, start)}"
        if not comma or not key.strip():
            raise ProjectError(f"{where}: an entry starts with its key and a comma.")
        fields, index = {}, 0
        while True:
            found = FIELD.match(rest, index)
            if not found:
                break
            fields[found[1].lower()], index = value(rest, found.end(), where)
        if rest[index:].strip(" \t\r\n,"):
            raise ProjectError(f"{where}: cannot read the field at {rest[index:index + 30].strip()!r}.")
        entries.append({"key": key.strip(), "doi": fields.get("doi") or doi_url(fields.get("url", "")),
                        "title": fields.get("title", ""), "year": first_year(fields.get("year") or
                                                                             fields.get("date", ""))})


def doi_url(url):
    return url if RESOLVED.match(url.strip()) else ""


def first_year(text):
    found = YEAR.search(text)
    return int(found[0]) if found else None


def text_of(record, key):
    """A text field of a CSL JSON record. Agencies send a string or a list of strings."""
    given = record.get(key)
    if isinstance(given, list):
        return " ".join(part for part in given if isinstance(part, str))
    return field(record, key)


def csl_title(record):
    """The title of a CSL JSON record, and the title with its subtitle when the record gives one."""
    title, subtitle = text_of(record, "title"), text_of(record, "subtitle")
    return [title] + ([f"{title}: {subtitle}"] if subtitle else [])


def csl_year(record):
    issued = record.get("issued")
    if not isinstance(issued, dict):
        return None
    parts = issued.get("date-parts")
    if isinstance(parts, list) and parts and isinstance(parts[0], list) and parts[0]:
        year = parts[0][0]
        return int(year) if isinstance(year, int) or (isinstance(year, str) and year.isdigit()) else None
    return first_year(field(issued, "raw") or field(issued, "literal"))


def csl(text, name):
    """The entries of a CSL JSON bibliography, the format that Zotero, pandoc and Quarto export."""
    records = from_json(text, name, ".")
    if not isinstance(records, list) or not all(isinstance(r, dict) for r in records):
        raise ProjectError(f"{name} should hold a list of CSL JSON records.")
    return [{"key": str(r.get("id", f"record {i}")), "doi": field(r, "DOI"), "title": csl_title(r)[0],
             "year": csl_year(r)} for i, r in enumerate(records, 1)]


def read(path):
    if path.suffix.lower() not in (".bib", ".json"):
        raise ProjectError(f"{path} is not a .bib or CSL JSON file: export the bibliography in one of these.")
    text = path.read_text(encoding="utf-8-sig")
    return bibtex(text, path.name) if path.suffix.lower() == ".bib" else csl(text, path.name)


def plain(title):
    """A title without LaTeX markup, HTML tags, accents, case, spaces and punctuation, so that the same title
    written in BibTeX and in an agency's record compares equal. Letters of every script are kept."""
    text = LETTER.sub(lambda match: LETTERS[match[1]], ACCENT.sub("", title))
    text = TAG.sub(" ", html.unescape(COMMAND.sub(" ", text)))
    text = unicodedata.normalize("NFKD", text)
    return "".join(char for char in text.casefold() if char.isalnum())


def normal_doi(given):
    """The DOI without a resolver prefix or LaTeX escapes, or None when it does not have the form of a DOI."""
    doi = DOI_PREFIX.sub("", re.sub(r"\\([_%&#])", r"\1", given.strip()).replace("{", "").replace("}", ""))
    return doi if DOI.fullmatch(doi) else None


def pause(retry_after):
    seconds = int(retry_after) if retry_after and retry_after.strip().isdigit() else PAUSE
    time.sleep(min(seconds, LONGEST_PAUSE))


def fetch(request):
    """One request to doi.org: ("record", record), ("problem", reason) when the DOI is not registered,
    ("unchecked", reason) when there is no answer to compare with, or ("again", (reason, Retry-After)) when a second
    try may succeed."""
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
            if response.status == 204:
                return "unchecked", "doi.org has no metadata for it: check it by hand"
            body = response.read(LIMIT + 1)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return "problem", "DOI not found"
        if error.code == 406:
            return "unchecked", "its agency gives no CSL JSON: check it by hand"
        if error.code == 429 or error.code >= 500:
            return "again", (f"doi.org answered with status {error.code}", error.headers.get("Retry-After"))
        return "unchecked", f"doi.org answered with status {error.code}"
    except (OSError, http.client.HTTPException) as error:
        return "again", (f"doi.org could not be reached ({getattr(error, 'reason', error)})", None)
    if len(body) > LIMIT:
        return "unchecked", "the answer is larger than 1 MiB"
    try:
        record = json.loads(body.decode("utf-8"))
    except ValueError:
        return "unchecked", "the answer is not CSL JSON"
    if not isinstance(record, dict):
        return "unchecked", "the answer is not a CSL JSON record"
    return "record", record


def lookup(resolver, doi):
    """The answer of fetch for a DOI, asked a second time after a pause when doi.org was busy or unreachable."""
    request = urllib.request.Request(resolver + urllib.parse.quote(doi, safe="/"),
                                     headers={"Accept": ACCEPT, "User-Agent": AGENT})
    kind, answer = fetch(request)
    if kind == "again":
        pause(answer[1])
        kind, answer = fetch(request)
    if kind == "again":
        return "unchecked", f"{answer[0]}, twice"
    return kind, answer


def differences(item, record):
    """What differs between an entry and the record of its DOI."""
    found = []
    titles = csl_title(record)
    if not item["title"].strip():
        found.append("the entry has no title")
    elif plain(item["title"]) not in {plain(t) for t in titles if t}:
        found.append(f"the title differs. Entry: \"{item['title']}\". DOI record: \"{titles[0]}\"")
    year = csl_year(record)
    if item["year"] and year and item["year"] != year:
        found.append(f"the year differs. Entry: {item['year']}. DOI record: {year}. Online and print years can "
                     "differ")
    return found


def check(items, resolver):
    problems, unchecked, without, answers = [], [], [], {}
    for item in items:
        label = item["key"]
        if not item["doi"].strip():
            without.append(label)
            continue
        doi = normal_doi(item["doi"])
        if doi is None:
            problems.append(f"{label}: \"{item['doi']}\" is not a DOI")
            continue
        if doi.casefold() not in answers:
            answers[doi.casefold()] = lookup(resolver, doi)
        kind, answer = answers[doi.casefold()]
        if kind == "record":
            problems.extend(f"{label} ({doi}): {difference}" for difference in differences(item, answer))
        else:
            (problems if kind == "problem" else unchecked).append(f"{label} ({doi}): {answer}")
    return problems, unchecked, without, len(answers)


def main(argv):
    parser = argparse.ArgumentParser(description="Check references against their DOI records.")
    parser.add_argument("files", nargs="*", type=Path, help="BibTeX or CSL JSON files (defaults to paper/*.bib)")
    parser.add_argument("--resolver", default=RESOLVER, help="the DOI resolver, for tests and local mirrors")
    args = parser.parse_args(argv)
    files = args.files or [local(path.relative_to(ROOT).as_posix()) for path in
                           sorted(local("paper").glob("*.bib"))]
    if not files:
        raise ProjectError("No .bib file in paper/: name the bibliography, as in "
                           "python3 tools/references.py paper/references.bib")
    items = [item for path in files for item in read(path)]
    if not items:
        print(f"No references in {', '.join(str(path) for path in files)}.")
        return 0
    problems, unchecked, without, asked = check(items, args.resolver.rstrip("/") + "/")
    for heading, lines in (("Problems", problems), ("Could not check", unchecked),
                           ("Without a DOI, to check against the publisher's page", without)):
        if lines:
            print(f"{heading}:\n" + "\n".join(f"- {line}" for line in lines))
    print(f"References: {len(items)}. DOIs asked at {args.resolver}: {asked}.")
    if problems or unchecked:
        return 1
    print("Every DOI matches its record.")
    return 0


if __name__ == "__main__":
    entry(main)
