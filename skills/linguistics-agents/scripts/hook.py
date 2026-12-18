"""The hooks of a research project for Claude Code, Codex and Posit Assistant. Each tool runs this script with its
own name and passes the event as JSON on standard input:

    python3 tools/hook.py claude-code | codex | posit-assistant

- When a session starts, it adds the session to ai_usage.csv, makes the raw data read-only and tells the agent the
  project's rules.
- Before a tool call, it stops changes to raw data and to tools/, reading raw data that hold personal data, git
  commands that discard or rewrite work, and commits in which check_project.py finds problems. A stopped call exits
  with code 2 and gives the reason on standard error, which all three tools pass to the agent.
- When the agent stops, it adds the tool version and the models to the log and, if the purpose of the session is
  still missing, asks the agent once to record it.

The hooks catch common mistakes. A command can still reach raw data in ways no pattern foresees.
"""
import glob
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

import ai_log
import check_project
from common import (CONFIG, DECISIONS, LOG, ROOT, ProjectError, check_regular, entry, field, git, git_root,
                    inside, load_config, protect)

SHELL = {"Bash", "bash", "shell", "exec_command"}
READING = {"Read", "read", "Grep", "Glob", "grep", "glob"}
WRITING = {"Edit", "Write", "MultiEdit", "NotebookEdit", "edit", "write", "apply_patch"}
PATH_KEYS = ("file_path", "path", "filePath", "notebook_path")
PATCH = re.compile(r"^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$", re.M)
OPERATORS = set(";|&()\n")
WRAPPERS = {"sudo", "env", "command", "time", "nohup", "exec", "xargs"}
KEYWORDS = {"{", "}", "!", "if", "then", "else", "elif", "do", "while", "until"}
GROUPS = {"{": 1, "}": -1, "<(": 1, ">(": 1}
ASSIGNMENT = re.compile(r"^[A-Za-z_]\w*=")
CHANGING = {"rm", "rmdir", "mv", "unlink", "shred", "truncate", "chmod", "chown", "dd", "tee"}
CHANGING_GIT = {"rm", "mv", "checkout", "restore", "clean", "reset", "stash"}
IN_PLACE = {"sed", "perl"}
GIT_OPTIONS_WITH_VALUE = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}
DISCARDS = ("This git command can discard or rewrite work ({}). Explain to the researcher what it would do. If they "
            "want it, they run it themselves.")
SHELLS = {"bash", "sh", "zsh"}
TOOLS = ROOT / CONFIG.parent
PERSONAL = ("The raw data in {}/ hold personal data. Do not open, list or print them. For restricted data, "
            "test the script on invented examples. The researcher runs it privately and reviews the output "
            "before sharing permitted results.")
OUTSIDE = " The command runs in {}, outside the project: change to the project folder first."
INLINE = (" A script given on the command line counts as reading every file it names, so change files with the "
          "editing tool.")
UNCHANGED = ("The raw data in {}/ are never changed, moved or deleted. Write derived data to data/ instead. If a raw "
             "file itself is wrong, tell the researcher.")
TOOLS_UNCHANGED = ("tools/ holds the checks and settings of the project, and the agent does not change them. Tell the "
                   "researcher what should change and why: they edit tools/config.json themselves, and "
                   "new_project.py --update refreshes the scripts.")
IMPORT = (" To import a new file that the researcher named, run mv -n FILE {}/ from the project root, with no other "
          "options and none of the characters $ ` * ? [ {{ }} in the command.")
FINGERPRINT = (" To get the checksum of a raw file, run python3 tools/workflow.py check --fingerprint FILE from the "
               "project root, with none of the characters $ ` * ? [ { } in the command.")
WRITES = {">", ">>", ">|", "&>", "&>>", "<>", ">&"}
REDIRECTS = WRITES | {"<", "<<", "<<<", "<&", "<(", ">("}
TEXT = {"echo", "printf"}
TEXT_OPTIONS = {"-n", "-e", "-E"}
TESTS = {"test": [], "[": ["]"], "[[": ["]]"]}
DEVICES = ("/dev/", "/proc/")
READ_ONLY = re.compile(r"[ugoa]*-w")
READ_ONLY_OPTIONS = {"-R", "-v"}
FOLDER_OPTIONS = {"-p", "-v", "--parents", "--verbose"}
IGNORE_OPTIONS = {"-v", "--verbose", "-q", "--quiet", "-n", "--non-matching", "--no-index"}
EXCLUSIONS = {"--exclude", "--exclude-dir"}
EXPANDS = re.compile(r"[`$*?\[{}]")
GLOBS = re.compile(r"[*?\[]")
BRACES = re.compile(r"\{([^{}]*,[^{}]*)\}")
EXPANSIONS = 256
GREPS = {"grep", "egrep", "fgrep"}
UNIGNORED = {"--no-ignore", "--no-ignore-vcs", "--unrestricted"}
PATTERN_OPTIONS = {"-e", "-f", "--regexp", "--file"}
OPTION_VALUES = PATTERN_OPTIONS | EXCLUSIONS | {"-A", "-B", "-C", "-m", "-d", "-D", "--directories"}
GREP_FLAGS = re.compile(r"-[abcEFGHiIhLlnopqRrsvVwxZ]+")
FIND_OPTIONS = {"-H", "-L", "-P", "-E", "-X", "-d", "-s", "-x"}
RECURSIVE = (" Commands that search or list everything below a folder reach {}/ from any folder above it. Name the "
             "folders to search, add --exclude-dir={} to grep, or use git grep, git ls-files or rg, which skip files "
             "that git ignores.")
HEREDOC = re.compile(r"""(.*?[^<])<<(-?)\s*(['"])(\w+)\3((?:[\s|;&<>)].*)?)""")
COMMIT_INPUT = re.compile(r"""\s*(?:[\w./ *-]+&&\s*)*git\s+commit(?:\s+-q)?\s+-F\s+-\s*""")
DOCUMENT_WORDS = re.compile(r"""[\s'"`(),;=\[\]{}<>|&]+""")


def heredocs(command):
    """Split the quoted heredocs, which the shell passes on unexpanded, from the rest of the command. Returns the
    rest and, for each document, its text, whether it is a commit message and the position in the rest of the
    simple command that reads it. A line with a quote left open, a comment or a backslash stays in the rest,
    since the shell would read it differently."""
    lines, kept, documents, i = command.split("\n"), [], [], 0
    while i < len(lines):
        match, end = HEREDOC.fullmatch(lines[i]), None
        if match:
            before = "\n".join(kept)
        if (match and not re.search(r"<<|#|\\", match[1] + match[5]) and whole(before) and whole(match[1]) and
                whole(match[5])):
            indent = r"\t*" if match[2] else ""
            end = next((j for j in range(i + 1, len(lines)) if re.fullmatch(rf"{indent}{match[4]}", lines[j])), None)
        if end is None:
            kept.append(lines[i])
            i += 1
            continue
        documents.append(("\n".join(lines[i + 1:end]), bool(COMMIT_INPUT.fullmatch(match[1]) and not match[5].strip()),
                          len(list(words(f"{before}\n{match[1]}"))) - 1))
        kept.append(f"{match[1]} {match[5]}")
        i = end + 1
    return "\n".join(kept), documents


def whole(text):
    """Whether a part of a command line closes every quote it opens."""
    try:
        list(words(text))
    except ValueError:
        return False
    return True


def parts(command):
    """Split simple commands, keeping Windows path separators and rejecting incomplete quotes. Each comes with
    whether its output stays out of other commands: it is not piped, it is not inside a group, a subshell or a
    substitution, and the line has no backticks. A # is read as text, so a comment counts as part of the command:
    shlex would end a word at a # that bash keeps, and hide what follows on the line."""
    lexer = shlex.shlex(command, posix=True, punctuation_chars="();<>|&\n")
    lexer.commenters = ""
    if os.name == "nt":
        lexer.escape = ""
    lexer.whitespace = " \t\r"
    lexer.whitespace_split = True
    quoted = "`" in command or "\\\n" in command
    depth, start, current = 0, 0, []
    for token in lexer:
        if token and set(token) <= OPERATORS:
            if current:
                yield current, not quoted and start == 0 and not (token.startswith("|") and token != "||")
            current = []
            depth += token.count("(") - token.count(")")
            continue
        if not current or token in ("<(", ">("):
            depth += GROUPS.get(token, 0)
            start = max(start, depth) if current else depth
        current.append(token)
    if current:
        yield current, not quoted and start == 0


def words(command):
    """The simple commands of a command line."""
    return (simple for simple, _ in parts(command))


def program(command):
    """The program a simple command runs, without variable settings, shell keywords such as then and wrappers such
    as sudo, and its arguments."""
    for index, word in enumerate(command):
        name = Path(word).name
        if not ASSIGNMENT.match(word) and name not in WRAPPERS and word not in KEYWORDS:
            return name, command[index + 1:]
    return "", []


def git_call(args):
    """The subcommand of a git call, its arguments and the folder given with -C."""
    folder, i = None, 0
    while i < len(args) and args[i].startswith("-"):
        if args[i] in GIT_OPTIONS_WITH_VALUE:
            folder = args[i + 1] if args[i] == "-C" and i + 1 < len(args) else folder
            i += 2
        else:
            i += 1
    return (args[i], args[i + 1:], folder) if i < len(args) else ("", [], folder)


def short_flags(args):
    return "".join(a[1:] for a in args if a.startswith("-") and not a.startswith("--"))


def discarding(sub, args):
    """What makes a git subcommand discard or rewrite work, or an empty string when it does neither."""
    flags, short = set(args), short_flags(args)
    if sub == "push" and (any(a.startswith(("--force", "+", ":")) for a in args) or flags & {"--mirror", "--delete"}
                          or set(short) & set("fd")):
        return "a forced push or a deleted branch on the remote"
    if sub == "reset" and "--hard" in flags:
        return "reset --hard throws away uncommitted changes"
    if sub == "clean" and ("--force" in flags or "f" in short):
        return "clean deletes untracked files"
    if sub == "checkout" and (flags & {"--", ".", "--force"} or "f" in short):
        return "checkout over files throws away their changes"
    if sub == "restore" and not (flags & {"--staged", "-S"} and not flags & {"--worktree", "-W"}):
        return "restore throws away changes to files"
    if sub == "branch" and ("D" in short or {"--delete", "--force"} <= flags):
        return "a branch deleted with its unmerged commits"
    if sub in ("rebase", "filter-branch", "filter-repo"):
        return f"{sub} rewrites history"
    if sub == "commit" and "--amend" in flags:
        return "commit --amend rewrites the last commit"
    if sub == "stash" and args[:1] in (["drop"], ["clear"]):
        return "stash drop and clear delete stashed changes"
    return ""


def shell_command(given):
    """The command line of a shell tool call: a string, or a list of words such as ["bash", "-lc", "..."]."""
    if isinstance(given, list) and all(isinstance(w, str) for w in given):
        if len(given) == 3 and Path(given[0]).name in SHELLS and given[1] in ("-c", "-lc"):
            return given[2]
        return shlex.join(given)
    return given if isinstance(given, str) else ""


def protected_path(path, folder):
    return inside(path, folder) or inside(path.resolve(), folder)


def expansions(word, cwd):
    """The paths that a word of a command can name once the shell expands its braces and wildcards, each with the
    text it came from."""
    texts, pending = [], [word]
    while pending:
        current = pending.pop()
        match = BRACES.search(current)
        if match:
            pending += [current[:match.start()] + part + current[match.end():] for part in match[1].split(",")]
        else:
            texts.append(current)
        if len(texts) + len(pending) > EXPANSIONS:
            raise ProjectError(f"Write out the paths in {word} before running the command.")
    for text in texts:
        path = os.path.expanduser(text)
        yield text, Path(cwd) / path
        if GLOBS.search(path):
            pattern = path if os.path.isabs(path) else os.path.join(glob.escape(str(cwd)), path)
            for index, name in enumerate(glob.iglob(pattern)):
                if index >= EXPANSIONS:
                    raise ProjectError("Too many matching paths. Name the files or narrow the search.")
                yield text, Path(name)


def mentions(word, cwd, folder, named):
    """Whether a word of a command names a folder of the project, such as the raw data, or something in it."""
    value = word.split("=", 1)[1] if word.startswith("-") and "=" in word else word
    if word.startswith("-f") and len(word) > 2:
        value = word[2:]
    for text, path in expansions(value, cwd):
        if protected_path(path, folder) or re.search(rf"(?<![\w.-]){re.escape(named.rstrip('/'))}(?![\w.-])", text):
            return True
        if "**" in path.parts and inside(folder, Path(*path.parts[:path.parts.index("**")]).resolve()):
            return True
    return False


def search_arguments(args, raw):
    """Identify grep's literal pattern, exclusions and search roots in one pass. Stop granting exceptions
    at an unfamiliar option. Its arguments could be files."""
    ignored, folders = set(), []
    pattern, excluded, options = False, False, True
    values = iter(enumerate(args))
    for i, word in values:
        flag, equal, value = word.partition("=")
        if options and word == "--":
            options = False
        elif options and flag in OPTION_VALUES:
            if not equal:
                i, value = next(values, (i, ""))
            if flag in PATTERN_OPTIONS:
                pattern = True
            if flag in EXCLUSIONS:
                ignored.add(i)
                if flag == "--exclude-dir" and value == raw.name:
                    excluded = True
        elif options and word.startswith("-"):
            if not GREP_FLAGS.fullmatch(word) and word not in {"--recursive", "--dereference-recursive"}:
                return set(), [".", *args]
        elif not pattern:
            ignored.add(i)
            pattern = True
        else:
            folders.append(word)
            options = False
    return ignored, [] if excluded else folders or ["."]


def recursive_folders(name, args, search_roots):
    """Return possible search roots, counting implicit searches from the current folder."""
    short = set(short_flags(args))
    words = [a for a in args if not a.startswith("-")]
    if name in GREPS and (short & {"r", "R"} or {"--recursive", "--dereference-recursive", "-d",
                                                "--directories=recurse", "--directories"} & set(args)):
        return search_roots
    if name == "rg" and ("u" in short or UNIGNORED & set(args)):
        folders = words if "--files" in args or set(args) & PATTERN_OPTIONS else words[1:]
    elif name == "ls" and ("R" in short or "--recursive" in args) or name == "tree":
        folders = words
    elif name == "find":
        start = next((i for i, a in enumerate(args) if a not in FIND_OPTIONS), len(args))
        end = next((i for i in range(start, len(args)) if args[i][:1] == "-" or args[i] in ("(", ")", "!")),
                   len(args))
        folders = args[start:end]
    else:
        return []
    return folders or ["."]


def reaches(folders, here, raw):
    """Whether an operation on a folder can reach the raw data below it."""
    return any("$" in folder or "`" in folder or inside(raw, path) or inside(raw.resolve(), path.resolve())
               for folder in folders for _, path in expansions(folder, here))


def read_only(name, args):
    """Whether a command only takes away write permission, as the hooks do for raw data when a session starts. Its
    files are written out, without options, wildcards or substitutions."""
    words = [a for a in args if a not in READ_ONLY_OPTIONS]
    return (name == "chmod" and len(words) > 1 and bool(READ_ONLY.fullmatch(words[0])) and
            not any(a[:1] == "-" or EXPANDS.search(a) for a in words[1:]))


def targets(simple, name, args, sub, here):
    """The words of a simple command that name what it changes: the arguments of a program that deletes, moves or
    changes files in place, and the files its output is written to."""
    found = [simple[i + 1] for i, word in enumerate(simple[:-1]) if word in WRITES]
    if name == "cp" and len(args) >= 2:
        destination = here / os.path.expanduser(args[-1])
        sources = [arg for arg in args[:-1] if not arg.startswith("-")]
        if protected_path(destination, TOOLS):
            found.append(args[-1])
        elif destination.is_dir():
            found.extend(str(destination / Path(arg).name) for arg in sources
                         if os.path.lexists(destination / Path(arg).name) or EXPANDS.search(arg))
        elif os.path.lexists(destination) or EXPANDS.search(args[-1]):
            found.append(args[-1])
    if (name in CHANGING and not read_only(name, args) or sub in CHANGING_GIT or
            (name in IN_PLACE and any(a.startswith("-i") for a in args))):
        found += args
    return found


def protected_change(matches, raw, named):
    if matches(raw, named):
        return UNCHANGED.format(named)
    if matches(TOOLS, CONFIG.parent.as_posix() + "/"):
        return TOOLS_UNCHANGED
    return ""


def commit_scope(args):
    """Select the snapshot Git will commit. Refuse paths and options that could select other contents."""
    scope = "staged"
    values = iter(args)
    for arg in values:
        if arg in ("-m", "--message"):
            if next(values, None) is None:
                return None
        elif arg in ("-F", "--file"):
            if next(values, None) != "-":
                return None
        elif arg == "--all":
            scope = "commit_all"
        elif arg in ("--quiet", "--verbose", "--signoff", "--no-edit", "-S", "--gpg-sign", "--no-gpg-sign"):
            continue
        elif not arg.startswith("--message="):
            flags = re.fullmatch(r"-([aqvs]*)(m.*)?", arg)
            if not flags or arg == "-" or (flags[2] == "m" and next(values, None) is None):
                return None
            if "a" in flags[1]:
                scope = "commit_all"
    return scope


def raw_operation(simple, here, raw):
    """Allow explicit checksum inputs and a single import with overwrite protection."""
    if simple[0] in ("python", "python3") and simple[1:4] == ["tools/workflow.py", "check", "--fingerprint"]:
        inputs = simple[4:]
        if inputs[-3:] == ["2", ">&", "1"]:
            inputs = inputs[:-3]
        return (here.resolve() == ROOT and bool(inputs) and
                all(re.fullmatch(r"[\w./ -]+", path) and not path.startswith("-") and
                    inside((here / path).resolve(), raw) for path in inputs))
    paths = simple[3:] if simple[2:3] == ["--"] else simple[2:]
    if simple[:2] != ["mv", "-n"] or len(paths) != 2 or paths[0].startswith("-"):
        return False
    source, target = (here / os.path.expanduser(arg) for arg in paths)
    if target.is_dir():
        target /= source.name
    if not inside(target.parent.resolve(), raw) or protected_path(source, raw) or protected_path(source, TOOLS):
        return False
    check_regular(source)
    return not os.path.lexists(target)


def advice(commands, here, raw, named):
    """How to run the raw data operations that a refused line seems to attempt, as the hook allows them."""
    found = [IMPORT.format(named) if name == "mv" and args and mentions(args[-1], here, raw, named) else
             FINGERPRINT if "--fingerprint" in simple else "" for simple, name, args in commands]
    return "".join(dict.fromkeys(found))


def file_output(simple, here):
    """Only accept one literal output file, with no other redirections or arguments."""
    return (len(simple) == 3 and simple[1] in {">", ">>"} and simple[2] not in REDIRECTS and
            not EXPANDS.search(simple[2]) and
            not str((here / os.path.expanduser(simple[2])).resolve()).startswith(DEVICES))


def literal_arguments(simple, patterns):
    """Positions that name files without reading them. Only direct calls qualify."""
    name, args = simple[0], simple[1:]
    if name in GREPS:
        return {i + 1 for i in patterns}
    if name == "rsync":
        found = set()
        values = iter(enumerate(args, 1))
        for i, word in values:
            if word == "--exclude":
                found.add(next(values, (i, ""))[0])
            elif word.startswith("--exclude="):
                found.add(i)
            elif not re.fullmatch(r"-[arvnz]+", word):
                break
        return found
    if name in TESTS:
        return {2} if len(args) >= 2 and args[0] in {"-e", "-f", "-s", "-d"} and args[2:] == TESTS[name] else set()
    options = {word for word in args if word.startswith("-")}
    if name == "git" and args[:1] == ["check-ignore"] and options <= IGNORE_OPTIONS:
        return set(range(2, len(simple)))
    if (name in TEXT and options <= TEXT_OPTIONS or name == "mkdir" and options <= FOLDER_OPTIONS or
            read_only(name, args)):
        return set(range(1, len(simple)))
    return set()


def recorded_text(simple, scope):
    """Whether a command only records literal text: a commit message or the purpose of a session."""
    if REDIRECTS & set(simple):
        return False
    if simple[:2] == ["git", "commit"]:
        return scope is not None
    return simple[0] in ("python", "python3") and simple[1:3] == ["tools/ai_log.py", "purpose"]


def outside(here):
    """The hint for a command that runs outside the project, or an empty string."""
    return "" if inside(here, ROOT) or inside(here.resolve(), ROOT) else OUTSIDE.format(here)


def shell_refusal(command, cwd, raw, named, personal):
    """Why a shell command may not run because of the raw data or tools/, or an empty string. A `cd` moves the
    folder that later paths in the line are read from. A quoted document is checked as text, since the program that
    reads it may open the files it names, unless it is a commit message or cat writes it to a file."""
    here = Path(cwd)
    command, documents = heredocs(command)
    try:
        split = list(parts(command))
    except ValueError as error:
        return f"Check the command quoting before running it ({error})."
    commands = [(simple, *program(simple)) for simple, _ in split]
    bodies = {reader: body for body, message, reader in documents if not message}
    if personal and any(i < 0 or i >= len(commands) for i in bodies):
        return "Use a separate command for each input document."
    for index, (simple, name, args) in enumerate(commands):
        alone = split[index][1]
        if personal and index in bodies and not (alone and simple[0] == "cat" and file_output(simple, here)):
            if any(mentions(w, here, raw, named) for w in DOCUMENT_WORDS.split(bodies[index]) if w):
                return PERSONAL.format(named) + INLINE + outside(here)
        sub, rest, folder = git_call(args) if name == "git" else ("", [], None)
        if sub:
            reason = discarding(sub, rest)
            if reason:
                return DISCARDS.format(reason)
        literal = not any(EXPANDS.search(word) for word in (args if simple[0] in TESTS else simple))
        if literal and raw_operation(simple, here, raw):
            continue
        scope = commit_scope(rest) if sub == "commit" else None
        message = literal and recorded_text(simple, scope)
        output = file_output(simple[-3:], here)
        plain, operands = (simple[:-2], args[:-2]) if output else (simple, args)
        patterns, roots = search_arguments(operands, raw) if name in GREPS else (set(), [])
        skipped = set()
        if alone and literal and not REDIRECTS.intersection(plain):
            skipped = literal_arguments(plain, patterns)
        if personal and not message and any(mentions(w, here, raw, named) for i, w in enumerate(simple)
                                            if i not in skipped):
            return PERSONAL.format(named) + advice(commands, here, raw, named) + outside(here)
        if personal and reaches(recursive_folders(name, operands, roots), here, raw):
            return PERSONAL.format(named) + RECURSIVE.format(named, raw.name)
        changed = targets(simple, name, operands, sub, here)
        if changed:
            reason = protected_change(lambda folder, label: any(mentions(w, here, folder, label) for w in changed),
                                      raw, named)
            if reason:
                return reason + advice(commands, here, raw, named) + outside(here)
        action = sub if name == "git" else name
        if action in ("mv", "rm", "rmdir"):
            paths = rest if name == "git" else operands
            if action == "mv" and not any(arg.startswith(("-t", "--target-directory")) for arg in paths):
                paths = paths[:-1]
            if reaches(paths, here / (folder or "."), raw):
                return "Do not move or remove a folder containing raw data."
        if name == "cd" and operands:
            here = here / os.path.expanduser(operands[-1])
        if sub == "commit" and git_root(here / (folder or ".")) == ROOT:
            if any(previous != "cd" for _, previous, _ in commands[:index]):
                return "Run the commit as a separate command so the checks see the final staged files."
            if scope is None:
                return "Stage the files first, then run git commit -m MESSAGE without paths."
            found = check_project.problems(ROOT, scope)
            if found:
                return ("The commit was stopped by tools/check_project.py. Review these issues with the researcher "
                        "before committing again.\n" + "\n".join(f"- {p}" for p in found))
    return ""


def tool_paths(given, cwd):
    """The files a file tool reads or changes: named in its input, or in the file headers of a patch."""
    found = []
    for key in PATH_KEYS:
        if field(given, key):
            found.append(given[key])
    for value in given.values():
        if isinstance(value, str):
            found += [match.strip() for match in PATCH.findall(value)]
    return [Path(cwd) / os.path.expanduser(path) for path in found]


def refused(event, config):
    """Why a tool call may not run, or an empty string when it may."""
    tool, given = field(event, "tool_name"), event.get("tool_input")
    if not tool or not isinstance(given, dict):
        return "The hook needs a tool name and its input."
    cwd = field(event, "cwd") or os.getcwd()
    raw, named, personal = ROOT / config["raw"], config["raw"], config.get("personal_data", True)
    if tool in SHELL:
        if "workdir" in given:
            if not field(given, "workdir").strip():
                return "Check the command working directory."
            cwd = (Path(cwd) / os.path.expanduser(given["workdir"])).resolve()
        command = shell_command(given.get("command", given.get("cmd")))
        if not command.strip() or "\x00" in command:
            return "The hook needs a shell command it can check."
        return shell_refusal(command, cwd, raw, named, personal)
    paths = tool_paths(given, cwd)
    if (tool in WRITING or tool.lower() == "read") and not paths:
        return "The hook could not determine the file path."
    if tool in WRITING:
        return protected_change(lambda folder, _: any(protected_path(p, folder) for p in paths), raw, named)
    if tool in READING and personal:
        pattern = field(given, "pattern" if tool.lower() == "glob" else "glob")
        if (any(protected_path(p, raw) for p in paths) or
                pattern and mentions(pattern, paths[0] if paths else cwd, raw, named)):
            return PERSONAL.format(named)
    return ""


def context(config, session):
    """What the agent is told when a session starts."""
    personal = " " + PERSONAL.format(config["raw"]) if config.get("personal_data", True) else ""
    return "\n".join([
        f"This research project was set up with the linguistics-agents skill {config.get('skill_version', '')}. "
        "Read AGENTS.md before you start, and use the skill if it is installed.",
        f"- This session is {session or 'without an id'} in {LOG}. Before you report work as done, record what it "
        f"was for: python3 tools/ai_log.py purpose \"...\" --session {session}",
        f"- The raw data in {config['raw']}/ are read-only.{personal}",
        f"- Analytic decisions belong to the researcher: propose them, and record the agreed ones in {DECISIONS}.",
        "- Commit only when the researcher agrees, with git commit as a command of its own: tools/check_project.py "
        "checks the staged files before each commit.",
    ])


def log_session(harness, event, config):
    """Adds the session to the log. Tool calls also add a missing session, since hooks that setup turns on can start
    after the session has begun."""
    ai_log.record(ROOT, field(event, "session_id"), models=[field(event, "model")], tool=ai_log.TOOLS[harness],
                  skill_version=config.get("skill_version", ""))


def start(harness, event, config):
    session = field(event, "session_id")
    log_session(harness, event, config)
    protect(ROOT / config["raw"])
    print(context(config, session))


def stop(harness, event):
    session = field(event, "session_id")
    version, models = ai_log.details(harness, event)
    row = ai_log.record(ROOT, session, models=models, tool=ai_log.TOOLS[harness], tool_version=version)
    changed = git(ROOT, "status", "--porcelain", "--", ".", f":(exclude){LOG.as_posix()}").strip()
    if row["purpose"] or event.get("stop_hook_active") or not changed:
        return
    print(json.dumps({"decision": "block", "reason": (
        f"Record what this session was for in {LOG}, in a few words (such as data cleaning, plotting code, model "
        f"fitting): python3 tools/ai_log.py purpose \"...\" --session {session}. Then finish your answer.")}))


def main(argv):
    if len(argv) != 1 or argv[0] not in ai_log.TOOLS:
        print(f"Usage: python3 tools/hook.py {' | '.join(ai_log.TOOLS)}", file=sys.stderr)
        return 1
    try:
        event = json.loads(sys.stdin.buffer.read().decode("utf-8", errors="replace"))
    except ValueError:
        print("tools/hook.py: the hook input is not JSON.", file=sys.stderr)
        return 1
    if not isinstance(event, dict):
        print("tools/hook.py: the hook input is not a JSON object.", file=sys.stderr)
        return 1
    name = event.get("hook_event_name")
    try:
        config = load_config(ROOT)
        if name == "SessionStart":
            start(argv[0], event, config)
        elif name == "Stop":
            stop(argv[0], event)
        elif name == "PreToolUse":
            reason = refused(event, config)
            if reason:
                print(reason, file=sys.stderr)
                return 2
            session = field(event, "session_id")
            if session and not any(row["session"] == session for row in ai_log.read_rows(ROOT)):
                log_session(argv[0], event, config)
    except (ProjectError, OSError, subprocess.CalledProcessError, RuntimeError, ValueError) as error:
        if name != "PreToolUse":
            raise
        print(f"Project check failed. Review before retrying. {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    entry(main)
