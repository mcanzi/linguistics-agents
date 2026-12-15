"""Find what could identify the authors in the files of a copy for anonymous review: their names and email
addresses from Git and CITATION.cff, the owners of the Git remotes, the home folder and any words the researcher
adds. workflow.py runs it with `archive --anonymous`. It prints the file, the line number and the term, never the
line itself, and lists the files that are not text, whose contents and document properties need a check by hand.
"""
import os
import re
import subprocess

from common import ROOT, git, has_git
from study import local

IDENT = re.compile(r"(.*?) <(.*?)>")
OWNER = re.compile(r"(?:://|@)[^/:]+[/:](?:.*/)?([^/]+)/[^/]+$")
NEW_ITEM = re.compile(r"\s*-\s")
CFF_NAME = re.compile(r"\s*(?:-\s+)?(given-names|family-names|name):\s*[\"']?([^\"'#]*?)[\"']?\s*$")


def citation_authors(path):
    """The authors in the authors list of a CITATION.cff, each as the full name and the family name, or as the
    name of an organisation."""
    authors, listed = [], False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line[:1] not in ("", " ", "-"):
            listed = line.startswith("authors:")
            continue
        if not listed:
            continue
        if NEW_ITEM.match(line):
            authors.append({})
        found = CFF_NAME.match(line)
        if found and authors:
            authors[-1][found[1]] = found[2].strip()
    names = []
    for author in authors:
        given, family = author.get("given-names", ""), author.get("family-names", "")
        names += [f"{given} {family}", family, author.get("name", "")]
    return names


def identifying_terms(hide, repository):
    """The words that could identify the authors in a copy for anonymous review, and where they come from. A Git
    identity that is not set is skipped with a note, since git var then fails."""
    terms, sources = [], []
    if repository:
        for variable in ("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT"):
            try:
                found = IDENT.match(git(ROOT, "var", variable))
            except subprocess.CalledProcessError as error:
                said = error.stderr.strip().splitlines()
                print(f"{variable} not searched: {said[-1] if said else 'git var failed'}")
                continue
            if found:
                name = found[1].strip()
                terms += [name, *name.split()[-1:], found[2]]
                sources.append("the Git name and email")
        owners = [OWNER.search(line.split()[1]) for line in git(ROOT, "remote", "-v").splitlines()]
        terms += [owner[1] for owner in owners if owner]
        sources.append("the Git remotes")
    home = os.path.expanduser("~")
    terms += [home, home.replace("\\", "/"), home.replace("/", "\\")]
    sources.append("the home folder")
    if (ROOT / "CITATION.cff").is_file():
        terms += citation_authors(ROOT / "CITATION.cff")
        sources.append("CITATION.cff")
    if hide:
        terms += hide
        sources.append("--hide")
    kept = {term.strip().casefold(): term.strip() for term in terms if len(term.strip()) > 1}
    return list(kept.values()), list(dict.fromkeys(sources))


def identifying(names, hide):
    """Where the identifying terms occur in the names and the text of the archive files, as whole words between
    characters that are not letters or digits, so that a name joined to other words with an underscore in a file
    name is found. Only the term and the line number are printed, never the line."""
    repository = has_git(ROOT)
    if not repository:
        print("No Git repository here, so the Git name, email and remotes were not searched.")
    terms, sources = identifying_terms(hide, repository)
    if not terms:
        return ["Nothing was searched, since no identifying terms were found: name them with --hide."]
    print(f"Searched the file names and text for {len(terms)} terms from {', '.join(sources)}.")
    alternatives = "|".join(map(re.escape, sorted(terms, key=len, reverse=True)))
    pattern = re.compile(rf"(?<![^\W_])({alternatives})(?![^\W_])", re.I)
    canonical = {term.casefold(): term for term in terms}

    def terms_in(text):
        return [canonical[term] for term in dict.fromkeys(match.casefold() for match in pattern.findall(text))]

    found, unread = [], []
    for name in names:
        found += [f'{name}: the file name has "{term}"' for term in terms_in(name)]
        try:
            text = local(name).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            unread.append(name)
            continue
        for number, line in enumerate(text.splitlines(), 1):
            found += [f'{name}:{number}: "{term}"' for term in terms_in(line)]
    if unread:
        print("Not text, so not searched. Check their contents and document properties by hand:")
        print("\n".join(unread))
    return found
