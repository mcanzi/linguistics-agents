# Reads shell commands before they run and refuses those that change raw data or tools/, open raw personal data, discard
# work in Git or commit files with problems. Commands that cannot be read are refused.

expands <- function(words) any(grepl(r"([$*?\[{}`])", words, perl = TRUE))

expand_braces <- function(word) {
  # A word with spaces or quotation marks was quoted, so the shell expands no braces in it. JSON is full of them.
  if (grepl("[\\s'\"]", word, perl = TRUE)) return(word)
  pending <- word
  texts <- character()
  while (length(pending)) {
    text <- pending[1]
    pending <- pending[-1]
    match <- regexpr("\\{[^{}]*,[^{}]*\\}", text)
    if (match < 0L) {
      texts <- c(texts, text)
    } else {
      end <- match + attr(match, "match.length") - 1L
      parts <- substr(text, match + 1, end - 1) |> strsplit(",", fixed = TRUE) |> unlist()
      if (substr(text, end - 1, end - 1) == ",") parts <- c(parts, "")
      pending <- c(pending, paste0(substr(text, 1, match - 1), parts, substring(text, end + 1)))
    }
    if (length(pending) + length(texts) > 256L) stop("Write out the paths in ", word, " before running the command.")
  }
  texts
}

expand_paths <- function(word, cwd) {
  texts <- expand_braces(word)
  matches <- Sys.glob(absolute(texts[grepl(r"([*?\[])", texts, perl = TRUE)], cwd))
  if (length(matches) > 5000L) stop("Too many matching paths. Name the files or narrow the search.")
  c(texts, matches)
}

mentions <- function(words, cwd, folder, named) {
  boundary <- word_pattern(named)
  for (word in words) {
    value <- if (startsWith(word, "-f") && nchar(word) > 2) substring(word, 3) else sub("^-[^=]*=", "", word)
    paths <- expand_paths(value, cwd)
    if (any(grepl(boundary, paths, perl = TRUE, ignore.case = TRUE)) || any_protected(paths, cwd, folder)) return(TRUE)
    for (path in paths[grepl("(^|/)\\*\\*(/|$)", paths)]) {
      prefix <- sub("(^|/)\\*\\*(/.*)?$", "\\1", path)
      if (inside(folder, resolved(prefix, cwd))) return(TRUE)
    }
  }
  FALSE
}

writes <- c(">", ">>", ">|", "&>", "&>>", "<>", ">&")
redirects <- c(writes, "<", "<<", "<<<", "<&", "<(", ">(")
greps <- c("grep", "egrep", "fgrep")
tests <- c("test", "[", "[[")
shells <- c("bash", "sh", "zsh")
moving <- c("mv", "move", "move-item", "mi")
removing <- c(moving, "rm", "rmdir", "trash", "remove-item", "ri", "del", "erase", "rd", "rename-item", "rni", "ren")
changing <- c(removing, "touch", "unlink", "shred", "truncate", "chmod", "chown", "chflags", "dd", "tee", "dos2unix",
              "unix2dos", "set-content", "sc", "add-content", "ac", "clear-content", "clc", "out-file")
copying <- c("cp", "install", "ln", "copy-item", "copy", "cpi")
compressing <- c("gzip", "gunzip", "bzip2", "bunzip2", "xz", "unxz")
runner <- c("Rscript", "--vanilla", "tools/run.R")

tokens <- function(command) {
  unquoted <- r"([^ \t\r\n();<>|&'"\\`]++)"
  quoted <- if (windows) '"[^"]*"' else r"("(?:[^"\\]++|\\[\s\S])*+")"
  # A backslash can continue a line on either platform. In Windows paths it separates folders.
  escaped <- if (windows) r"((?<=[ \t])\\[;()]|\\\n|\\)" else r"(\\[\s\S])"
  segment <- paste0("(?:'[^']*'|", quoted, "|", escaped, "|", unquoted, ")")
  # Only a # at the start of a word begins a comment. bash keeps the one in a#b.
  comment <- "(?<![^ \\t\\r\\n();<>|&])#[^\\n]*"
  pattern <- paste0("\\G(?:[ \\t\\r]+|[();<>|&\\n]+|", comment, "|`|", segment, "++)")
  parts <- regmatches(command, gregexpr(pattern, command, perl = TRUE))[[1]]
  if (paste(parts, collapse = "") != command) stop("Check the command quoting before running it.")
  # The two forms `date` and $(date) run the same command.
  ticks <- which(parts == "`")
  parts <- as.list(parts)
  parts[ticks] <- rep_len(list(c("$", "("), ")"), length(ticks))
  parts <- as.character(unlist(parts))
  parts <- parts[!grepl("^[ \t\r#]", parts) & parts != "\\\n"]
  # A quoted separator, such as the \; that ends find -exec, stays quoted because it does not end the command.
  quoted_separator <- grepl("^['\"\\\\][;|&()]+['\"]?$", parts)
  for (i in setdiff(grep("['\"\\\\]", parts), which(quoted_separator))) {
    pieces <- regmatches(parts[i], gregexpr(segment, parts[i], perl = TRUE))[[1]]
    for (j in seq_along(pieces)) {
      piece <- pieces[j]
      start <- substr(piece, 1, 1)
      if (start %in% c("'", '"')) {
        piece <- substr(piece, 2, nchar(piece) - 1)
        if (start == '"') {
          piece <- gsub("\\\n", "", piece, fixed = TRUE)
          if (!windows) piece <- gsub('\\\\(["\\\\])', "\\1", piece)
        }
      } else if (piece == "\\\n") {
        piece <- ""
      } else if (!windows && start == "\\") {
        piece <- substring(piece, 2)
      }
      pieces[j] <- piece
    }
    parts[i] <- paste(pieces, collapse = "")
  }
  parts
}

# Programs that run another one, each with its options that take the next word as their value.
wrappers <- list(
  sudo = c("-u", "-g", "-C", "-D", "-h", "-p", "-r", "-t", "-T", "-U", "--user", "--group", "--chdir", "--host",
           "--prompt", "--role", "--type"),
  env = c("-u", "-C", "-P", "--unset", "--chdir"),
  xargs = c("-n", "-I", "-L", "-P", "-s", "-S", "-E", "-d", "-a", "-J", "-R", "--max-args", "--max-procs",
            "--max-chars", "--delimiter", "--arg-file"),
  time = c("-o", "-f"), exec = "-a", command = character(), nohup = character(),
  timeout = c("-k", "-s", "--kill-after", "--signal"), gtimeout = c("-k", "-s", "--kill-after", "--signal"),
  nice = c("-n", "--adjustment"), stdbuf = c("-i", "-o", "-e"), caffeinate = c("-t", "-w")
)

program <- function(words, alone, level = 0L, outer = 0L) {
  keywords <- c("{", "}", "!", "if", "then", "else", "elif", "do", "while", "until")
  wrapper <- ""
  duration <- FALSE
  i <- 1L
  while (i <= length(words)) {
    word <- words[i]
    option <- nzchar(wrapper) && startsWith(word, "-")
    if (basename(word) %in% names(wrappers)) {
      wrapper <- basename(word)
      duration <- wrapper %in% c("timeout", "gtimeout")
    } else if (!option && duration) {
      duration <- FALSE
    } else if (!option && !word %in% keywords && !grepl("^[A-Za-z_]\\w*=", word)) {
      break
    }
    i <- i + 1L + (option && word %in% wrappers[[wrapper]])
  }
  name <- if (i <= length(words)) program_name(words[i]) else ""
  list(words = words, name = name, args = tail(words, -i), alone = alone, level = level, outer = outer)
}

commands <- function(text) {
  parts <- tokens(text)
  quoted <- grepl("`", text, fixed = TRUE) || grepl(r"(\\\r?\n)", text)
  depth <- level <- outer <- 0L
  start <- 1L
  result <- list()
  for (end in c(which(grepl("^[;|&()\n]+$", parts)), length(parts) + 1L)) {
    operator <- if (end <= length(parts)) parts[end] else ""
    if (end > start) {
      words <- parts[start:(end - 1L)]
      substituted <- sum(words %in% c("<(", ">("))
      depth <- depth + (words[1] == "{") - (words[1] == "}") + substituted
      piped <- startsWith(operator, "|") && operator != "||"
      result[[length(result) + 1L]] <- program(words, !quoted && depth == 0L && !piped, level, outer)
      outer <- level
    }
    opened <- cumsum(c("(" = 1L, ")" = -1L)[strsplit(gsub("[^()]", "", operator), "")[[1]]])
    outer <- max(0L, min(outer, level + opened))
    change <- tail(c(0L, opened), 1)
    depth <- depth + change
    level <- max(0L, level + change + if (end > start) substituted else 0L)
    start <- end + 1L
  }
  result
}

# Values of the variables that a command sets itself, so rm "$f" in a loop is checked on the files of the loop.
fill <- function(words, known) {
  for (name in names(known)) {
    pattern <- paste0("\\$(?:\\{\\Q", name, "\\E\\}|\\Q", name, "\\E(?!\\w))")
    if (!any(grepl(pattern, words, perl = TRUE))) next
    values <- gsub("\\", "\\\\", known[[name]], fixed = TRUE)
    words <- unlist(lapply(words, \(word) unique(vapply(values, gsub, "", pattern = pattern, x = word, perl = TRUE))))
  }
  words
}

fill_call <- function(call, known) {
  if (!any(grepl("$", call$words, fixed = TRUE))) return(call)
  words <- unlist(lapply(call$words, fill, known = known))
  program(words, call$alone, call$level, call$outer)
}

assignments <- function(call) {
  words <- if (!nzchar(call$name)) call$words else if (call$name %in% c("export", "local", "readonly")) call$args
  words <- grep("^[A-Za-z_]\\w*=", words, value = TRUE)
  values <- as.list(setNames(sub("^[^=]*=", "", words), sub("=.*", "", words)))
  if (call$name == "for" && identical(call$args[2], "in")) values[[call$args[1]]] <- tail(call$args, -2)
  values
}

# The usual form of a long message, "$(cat <<'EOF' ... EOF)", holds only text.
quote_documents <- function(command) {
  document <- r"--((?s)"\$\(\s*cat\s+<<-?\s*(['"])(\w+)\1[ \t]*\n(.*?)\n[ \t]*\2[ \t]*\n?\s*\)")--"
  done <- ""
  repeat {
    found <- regexec(document, command, perl = TRUE)
    parts <- regmatches(command, found)[[1]]
    if (!length(parts)) return(paste0(done, command))
    start <- found[[1]][1]
    end <- start + nchar(parts[1])
    before <- paste0(done, substr(command, 1L, start - 1L))
    text <- if (!readable(before)) parts[1] else paste0("'", gsub("'", "'\"'\"'", parts[4], fixed = TRUE), "'")
    done <- paste0(before, text)
    command <- substring(command, end)
  }
}

readable <- function(text) tryCatch(is.character(tokens(text)), error = \(error) FALSE)

parse_shell <- function(command) {
  command <- gsub("\r\n", "\n", command, fixed = TRUE)
  if (grepl("<<", command, fixed = TRUE)) command <- quote_documents(command)
  if (!grepl("<<", command, fixed = TRUE)) return(list(calls = commands(command), bodies = list()))
  lines <- strsplit(command, "\n", fixed = TRUE)[[1]]
  kept <- character()
  bodies <- list()
  marker <- r"(^(.*?[^<])<<(-?)\s*(['"]?)(\w+)\3((?:[\s|;&<>)].*)?)$)"
  commit <- r"(^\s*(?:[\w./ *-]+&&\s*)*git\s+commit(?:\s+-q)?\s+-F\s+-\s*$)"
  i <- 1L
  while (i <= length(lines)) {
    marker_parts <- regmatches(lines[i], regexec(marker, lines[i], perl = TRUE))[[1]]
    if (length(marker_parts)) before <- paste(kept, collapse = "\n")
    if (length(marker_parts) && !grepl("<<|#|\\\\", paste0(marker_parts[2], marker_parts[6])) &&
        readable(before) && readable(marker_parts[2]) && readable(marker_parts[6])) {
      rest <- tail(lines, -i)
      end <- match(marker_parts[5], if (nzchar(marker_parts[3])) sub("^\t*", "", rest) else rest)
      # Without quotes around its marker, a document can hold commands that the shell runs.
      runs <- !nzchar(marker_parts[4]) && any(grepl("`|[$][(]", head(rest, end - 1L)))
      if (!is.na(end) && !runs) {
        if (!grepl(commit, marker_parts[2], perl = TRUE) || nzchar(trimws(marker_parts[6]))) {
          reader <- length(commands(paste(before, marker_parts[2], sep = "\n")))
          if (!reader) stop("Use a separate command for each input document.")
          bodies[[reader]] <- paste(head(rest, end - 1L), collapse = "\n")
        }
        kept <- c(kept, paste(marker_parts[2], marker_parts[6]))
        i <- i + end + 1L
        next
      }
    }
    kept <- c(kept, lines[i])
    i <- i + 1L
  }
  list(calls = commands(paste(kept, collapse = "\n")), bodies = bodies)
}

short_flags <- function(args) {
  substring(grep("^-[^-]", args, value = TRUE), 2) |> paste(collapse = "")
}

existing_files <- function(words, cwd) {
  redirect <- which(words %in% redirects)
  stream <- redirect[grepl("^[0-9]$", c("", words)[redirect])] - 1L
  words <- words[!seq_along(words) %in% c(stream, redirect, redirect + 1L)]
  length(words) > 0 && any(file.exists(absolute(unlist(lapply(words, expand_paths, cwd = cwd)), cwd)))
}

git_call <- function(args, cwd) {
  i <- 1L
  while (i <= length(args) && startsWith(args[i], "-")) {
    if (args[i] == "-C" && i < length(args)) cwd <- absolute(args[i + 1], cwd)
    takes_value <- args[i] %in% c("-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path")
    i <- i + 1L + takes_value
  }
  sub <- if (i <= length(args)) args[i] else ""
  rest <- tail(args, -i)
  short <- short_flags(rest)
  has <- function(...) any(rest %in% c(...))
  reason <- switch(sub,
    push = if (any(grepl("^(--force|[+:])", rest)) || has("--mirror", "--delete") || grepl("[fd]", short))
      "a forced push or a deleted branch on the remote",
    reset = if (has("--hard")) "reset --hard throws away uncommitted changes",
    clean = if (has("--force") || grepl("f", short)) "clean deletes untracked files",
    checkout = if (has("--", ".", "--force") || grepl("f", short) ||
                   (!grepl("[bB]", short) && !has("--orphan") && existing_files(rest, cwd)))
      "checkout over files throws away their changes",
    switch = if (has("--discard-changes", "--force") || grepl("f", short))
      "switch throws away uncommitted changes with this option",
    restore = if (!has("--staged", "-S") || has("--worktree", "-W")) "restore throws away changes to files",
    branch = if (grepl("D", short) || (has("--delete") && has("--force"))) "a branch deleted with its unmerged commits",
    rebase = , "filter-branch" = , "filter-repo" = paste(sub, "rewrites history"),
    commit = if (has("--amend")) "commit --amend rewrites the last commit",
    stash = if (rest[1] %in% c("drop", "clear")) "stash drop and clear delete stashed changes"
  )
  if (length(reason)) {
    stop("This git command can discard or rewrite work (", reason,
         "). Explain the consequences to the researcher. If they want it, they run it themselves.")
  }
  list(sub = sub, rest = rest, cwd = cwd)
}

check_commit <- function(call, previous) {
  if (!identical(git_root(call$cwd), root)) return(invisible())
  if (any(previous != "cd")) stop("Run the commit as a separate command so the checks see the final staged files.")
  if (is.null(call$scope)) stop("Stage the files first, then run git commit -m MESSAGE without paths.")
  issues <- problems(call$scope)
  if (length(issues)) stop("The commit was stopped by tools/check_project.R.\n", paste(issues, collapse = "\n"))
}

commit_scope <- function(args) {
  harmless <- c("--all", "--quiet", "--verbose", "--signoff", "--no-edit", "-S", "--gpg-sign", "--no-gpg-sign")
  scope <- "staged"
  pending <- ""
  for (arg in args) {
    if (nzchar(pending)) {
      if (pending == "file" && arg != "-") return(NULL)
      pending <- ""
      next
    }
    if (arg == "--message" || grepl("^-[aqvs]*m$", arg)) {
      pending <- "message"
    } else if (arg %in% c("-F", "--file")) {
      pending <- "file"
    } else if (!arg %in% harmless && !grepl("^(--message=|-[aqvs]+$|-[aqvs]*m)", arg)) {
      return(NULL)
    }
    if (arg == "--all" || grepl("^-[qvs]*a", arg)) scope <- "commit_all"
  }
  if (!nzchar(pending)) scope
}

literal_message <- function(words, operation) {
  if (any(words %in% redirects)) return(FALSE)
  identical(words[1:5], c(runner, "ai_log", "purpose")) ||
    (identical(words[1:2], c("git", "commit")) && !is.null(operation$scope))
}

raw_operation <- function(words, cwd, raw) {
  if (identical(words[1:6], c(runner, "workflow", "check", "--fingerprint"))) {
    files <- tail(words, -6)
    if (identical(tail(files, 3), c("2", ">&", "1"))) files <- head(files, -3)
    if (resolved(cwd, root) != root || !length(files) || any(startsWith(files, "-"))) return(FALSE)
    if (!all(grepl("^[[:alnum:]_./ -]+$", files))) return(FALSE)
    return(all(vapply(files, \(file) inside(resolved(file, cwd), raw, ignore_case = windows), logical(1))))
  }
  if (!identical(words[1:2], c("mv", "-n"))) return(FALSE)
  paths <- tail(words, if (identical(words[3], "--")) -3 else -2)
  if (length(paths) != 2 || startsWith(paths[1], "-")) return(FALSE)
  source <- absolute(paths[1], cwd)
  target <- absolute(paths[2], cwd)
  if (dir.exists(target)) target <- file.path(target, basename(source))
  if (!inside(resolved(dirname(target), cwd), raw, ignore_case = windows) || any_protected(source, cwd, raw) ||
      any_protected(source, cwd, tools_dir) || any_protected(source, cwd, pi_extension())) return(FALSE)
  check_regular(source)
  !file.exists(target) && !is_link(target)
}

file_output <- function(words, cwd) {
  length(words) == 3 && words[2] %in% c(">", ">>") && !words[3] %in% redirects && !expands(words[3]) &&
    !grepl("^/(dev|proc)/", resolved(words[3], cwd))
}

read_only <- function(name, args) {
  words <- args[!args %in% c("-R", "-v")]
  name == "chmod" && length(words) > 1 && grepl("^[ugoa]*-w$", words[1]) &&
    !any(startsWith(words[-1], "-")) && !any(grepl("[$`]", words[-1]))
}

edits <- function(name, args) {
  switch(name,
    sed = , gsed = any(grepl("^(-[EnrsuzlaI]*[iI]|--in-place)", args)),
    perl = any(grepl("^-[0-9acdlnpsSwWX]*i", args)),
    FALSE)
}

# The files that sed and perl edit in place, without the script, which can hold a path as text.
edited <- function(name, args) {
  scripts <- grep("^(-[0-9a-zA-Z]*e|--expression)$", args) + 1L
  files <- args[!seq_along(args) %in% scripts & !startsWith(args, "-") & nzchar(args)]
  if (length(scripts) || name == "perl") files else files[-1]
}

changes_files <- function(name, args) {
  if (name == "find") return(find_changes(args))
  if (name %in% shells) {
    script <- args[grep("^-[a-z]*c$", args)[1] + 1L]
    return(!is.na(script) && any(vapply(commands(script), \(call) changes_files(call$name, call$args), logical(1))))
  }
  if (name %in% compressing) return(!any(grepl("^(-[^-]*[cklt]|--(stdout|keep|list|test)$)", args)))
  (name %in% changing && !read_only(name, args)) || edits(name, args)
}

find_changes <- function(args) {
  changes <- function(start) {
    rest <- tail(args, -start)
    end <- match(TRUE, rest %in% c("\\;", "';'", '";"', "+"), length(rest) + 1L)
    call <- program(gsub("{}", "file", head(rest, end - 1L), fixed = TRUE), FALSE)
    changes_files(call$name, call$args)
  }
  starts <- which(args %in% c("-exec", "-execdir", "-ok", "-okdir"))
  "-delete" %in% args || any(vapply(starts, changes, logical(1)))
}

targets <- function(words, name, args, sub, cwd) {
  found <- words[which(head(words, -1) %in% writes) + 1L]
  if (name == "sort") found <- c(found, args[which(args == "-o") + 1L])
  if (name == "rsync") found <- c(found, tail(args, 1))
  if (name %in% copying && length(args) >= 2L) {
    last <- tail(args, 1)
    destination <- absolute(last, cwd)
    if (any_protected(last, cwd, tools_dir)) {
      found <- c(found, last)
    } else if (dir.exists(destination)) {
      for (source in head(args, -1)) {
        if (startsWith(source, "-")) next
        path <- file.path(destination, basename(source))
        if (file.exists(path) || is_link(path) || expands(source)) found <- c(found, path)
      }
    } else if (file.exists(destination) || is_link(destination) || expands(last)) {
      found <- c(found, last)
    }
  }
  if (edits(name, args)) {
    found <- c(found, edited(name, args))
  } else if (changes_files(name, args) ||
             sub %in% c("rm", "mv", "checkout", "restore", "clean", "reset", "stash")) {
    found <- c(found, args)
  }
  found
}

pattern_options <- c("-e", "-f", "--regexp", "--file")
recursive_options <- c("--recursive", "--dereference-recursive")
output_options <- c("--line-number", "--ignore-case", "--files-with-matches", "--files-without-match", "--count",
                    "--only-matching", "--no-messages", "--quiet", "--word-regexp", "--line-regexp", "--invert-match",
                    "--extended-regexp", "--fixed-strings", "--perl-regexp", "--with-filename", "--no-filename",
                    "--color", "--colour")
# Options of the search programs that take the next word as their value.
search_values <- list(
  rsync = "--exclude",
  tree = c("-L", "-I", "-P", "-o", "--filelimit", "--sort", "--charset"),
  rg = c(pattern_options, "-d", "--max-depth", "-g", "--glob", "--iglob", "-t", "-T", "--type", "--type-not",
         "-A", "-B", "-C", "-m", "-j"),
  fd = c("-d", "--max-depth", "-e", "--extension", "-t", "--type", "-E", "--exclude", "-j")
)

search_arguments <- function(args, raw) {
  exclusions <- c("--exclude", "--exclude-dir")
  values <- c(pattern_options, exclusions, "--include", "--max-count", "--context", "--after-context",
              "--before-context", "-A", "-B", "-C", "-m", "-d", "-D", "--directories")
  ignored <- first <- integer()
  folders <- character()
  pattern <- excluded <- FALSE
  options <- TRUE
  i <- 1L
  while (i <= length(args)) {
    word <- args[i]
    flag <- sub("=.*", "", word)
    if (options && word == "--") {
      options <- FALSE
    } else if (options && flag %in% values) {
      if (flag == word) {
        i <- i + 1L
        value <- args[i]
      } else {
        value <- sub("^[^=]*=", "", word)
      }
      if (flag %in% pattern_options) {
        pattern <- TRUE
        # With the pattern in an option, the first other word is a file.
        folders <- c(args[first], folders)
        ignored <- setdiff(ignored, first)
      }
      if (flag %in% exclusions) {
        ignored <- c(ignored, i)
        if (flag == "--exclude-dir" && basename(raw) %in% expand_braces(value)) excluded <- TRUE
      }
    } else if (options && startsWith(word, "-")) {
      if (!grepl("^-[abcEFGHiIhLlnoPpqRrsvVwxzZ]*([ABCm]?[0-9]+)?$", word) &&
          !flag %in% c(recursive_options, output_options)) {
        return(list(ignored = integer(), folders = c(".", args)))
      }
    } else if (!pattern) {
      first <- i
      ignored <- c(ignored, i)
      pattern <- TRUE
    } else {
      folders <- c(folders, word)
    }
    i <- i + 1L
  }
  if (!length(folders)) folders <- "."
  list(ignored = ignored, folders = if (excluded) character() else folders)
}

recursive_folders <- function(name, args, search, named) {
  flags <- short_flags(args)
  folders <- args[!startsWith(args, "-") & !c("", head(args, -1)) %in% search_values[[name]]]
  if (name %in% greps && (grepl("[rR]", flags) ||
      any(args %in% c(recursive_options, "-d", "--directories=recurse", "--directories")))) {
    return(search$folders)
  }
  # rg and fd skip the raw folder because Git ignores it, unless an option turns that off.
  if (name %in% c("rg", "fd")) {
    if (!grepl(if (name == "rg") "[ug]" else "[uI]", flags) &&
        !any(grepl("^--(no-ignore|no-ignore-vcs|unrestricted|i?glob)(=|$)", args)) &&
        raw_ignored(named)) return(character())
    # An unrecognised option may consume what looks like the search pattern or the folder.
    options <- args[startsWith(args, "-")]
    known <- c(search_values[[name]], "--files", "--no-ignore", "--no-ignore-vcs", "--unrestricted")
    if (any(!options %in% known & !grepl("^-[uinIHhlsv]+$", options))) return(c(".", folders))
    if (name == "fd" || !any(args %in% c("--files", pattern_options))) folders <- folders[-1]
  } else if (name == "find") {
    flags <- c("-H", "-L", "-P", "-E", "-X", "-d", "-s", "-x")
    start <- match(FALSE, args %in% flags, length(args) + 1L)
    paths <- args[seq_along(args) >= start]
    end <- match(TRUE, grepl("^(-|['\"\\\\]?[()!])", paths), length(paths) + 1L)
    folders <- head(paths, end - 1L)
  } else if (name %in% c("tar", "zip", "cp", "rsync")) {
    # A copy of the raw folder in an archive or another folder is no longer protected.
    whole <- if (name == "tar") any(grepl("^(-?[a-zA-Z]*c[a-zA-Z]*|--create)$", args[1])) else grepl("[rRa]", flags)
    if (!whole) return(character())
    folders <- if (name %in% c("cp", "rsync")) head(folders, -1) else folders[-1]
    if (isTRUE(search$excluded)) return(setdiff(folders, c(".", "./")))
  } else if (name %in% c("get-childitem", "gci", "dir")) {
    if (!any(grepl("^-r", args, ignore.case = TRUE))) return(character())
  } else if (name != "tree" && !(name == "ls" && (grepl("R", flags) || "--recursive" %in% args))) {
    return(character())
  }
  if (length(folders)) folders else "."
}

# How many folders deep find, tree, rg and fd look. They list a folder one level before they open it.
search_depth <- function(name, args) {
  options <- switch(name, find = "-maxdepth", tree = "-L", rg = , fd = c("-d", "--max-depth"))
  if (is.null(options) || any(grepl("^-(exec|ok)", args))) return(Inf)
  value <- args[match(TRUE, args %in% options) + 1L]
  if (is.na(value) || !grepl("^[0-9]+$", value)) Inf else as.numeric(value)
}

literal_arguments <- function(words, search) {
  name <- words[1]
  args <- words[-1]
  if (name %in% greps) return(search$ignored + 1L)
  if (name == "rsync") {
    ignored <- integer()
    i <- 2L
    while (i <= length(words)) {
      word <- words[i]
      i <- i + 1L
      if (word == "--exclude") i <- i + 1L
      if (grepl("^--exclude(=|$)", word)) {
        ignored <- c(ignored, i - 1L)
      } else if (!grepl("^-[arvnz]+$", word)) {
        break
      }
    }
    return(ignored)
  }
  if (name %in% tests) {
    close <- switch(name, test = character(), "[" = "]", "[[" = "]]")
    if (length(args) >= 2 && args[1] %in% c("-e", "-f", "-s", "-d") && identical(tail(args, -2), close)) return(3L)
  }
  options <- args[startsWith(args, "-")]
  if (name == "git" && identical(args[1], "check-ignore") &&
      all(options %in% c("-v", "--verbose", "-q", "--quiet", "-n", "--non-matching", "--no-index"))) {
    return(seq_along(words)[-c(1, 2)])
  }
  if ((name %in% c("echo", "printf") && all(options %in% c("-n", "-e", "-E"))) ||
      (name == "mkdir" && all(options %in% c("-p", "-v", "--parents", "--verbose"))) || read_only(name, args)) {
    return(seq_along(words)[-1])
  }
  integer()
}

advice <- function(calls, cwd, raw, named) {
  hints <- character()
  for (call in calls) {
    if (call$name == "mv" && length(call$args) && mentions(tail(call$args, 1), cwd, raw, named)) {
      hints <- c(hints, paste0(" To import a new file the researcher named, run mv -n FILE ", named,
                              "/ from the project root, with no other options and none of the characters ",
                              "$ ` * ? [ { } in the command."))
    } else if ("--fingerprint" %in% call$words) {
      hints <- c(hints, paste0(" Run Rscript --vanilla tools/run.R workflow check --fingerprint FILE from the project ",
                              "root, with none of the characters $ ` * ? [ { } in the command."))
    }
  }
  if (!any_protected(cwd, root, root)) {
    hints <- c(hints, paste0(" The command runs in ", cwd,
                             ", outside the project. Change to the project folder first."))
  }
  paste(unique(hints), collapse = "")
}

reaches <- function(folders, cwd, raw, depth = Inf) {
  paths <- unlist(lapply(folders, expand_paths, cwd = cwd))
  levels <- \(path) lengths(regmatches(path, gregexpr("/", path)))
  above <- \(path) inside(raw, path) && levels(raw) - levels(path) < depth
  parent <- \(path) above(absolute(path, cwd)) || above(resolved(path, cwd))
  any(grepl("[$`]", folders)) || any(vapply(paths, parent, logical(1)))
}

text_words <- function(text) {
  words <- unique(strsplit(text, r"([\s'"`(),;=\[\]{}<>|&]+)", perl = TRUE)[[1]])
  # A word such as ** in Python code is an operator and not a path.
  grep("[[:alnum:]]", sub(":$", "", words), value = TRUE)
}

quoted_paths <- function(code) {
  quoted <- regmatches(code, gregexpr(r"((['"])(.*?)\1)", code, perl = TRUE))[[1]]
  gsub(r"(^['"]|['"]$)", "", quoted)
}

# Inspect R expressions without evaluating them. Only combine known strings.
inspect_r <- function(code, check, personal, cwd, raw) {
  known <- list()
  visit <- function(node) {
    if (is.character(node)) return(node)
    if (is.symbol(node)) return(known[[as.character(node)]])
    if (!is.call(node)) return(NULL)
    name <- sub("^.*::", "", deparse1(node[[1]]))
    args <- as.list(node)[-1]
    values <- lapply(args, visit)
    if (name %in% c("<-", "=") && is.symbol(node[[2]])) known[[as.character(node[[2]])]] <<- values[[2]]
    paths <- unlist(values, use.names = FALSE)
    if (name %in% c("file.path", "here", "paste0", "paste")) {
      if (all(vapply(values, is_text, logical(1)))) {
        if (sum(nchar(paths, "bytes")) > 65536L) stop("Use shorter paths in inline R code.")
        if (name == "here") return(do.call(file.path, c(list(root), values)))
        return(do.call(switch(name, file.path = file.path, paste = paste, paste0), values))
      }
      if (name %in% c("file.path", "here")) stop("Use explicit file paths in inline R code.")
      return(NA_character_)
    }
    if (personal && name %in% c("list.files", "list.dirs", "dir")) {
      first <- length(args) && (is.null(names(args)) || !nzchar(names(args)[1]))
      path <- if ("path" %in% names(args)) values[["path"]] else if (first) values[[1]] else "."
      recursive <- args[["recursive"]]
      if (is.null(recursive)) recursive <- name == "list.dirs"
      if (!identical(recursive, FALSE) && (!is_text(path) || reaches(path, cwd, raw))) {
        stop("The recursive listing can reach personal data. Name a specific source folder.")
      }
    }
    reads <- grepl("^(read|fread|load|source|list[.]|dir$)", name)
    if (personal && reads && anyNA(paths)) stop("Use explicit file paths in inline R code.")
    if (name == "file") {
      mode <- if ("open" %in% names(values)) values[["open"]] else if (length(values) >= 2L) values[[2]] else ""
      writing <- !is_text(mode) || grepl("[wax+]", mode)
      description <- if ("description" %in% names(values)) values[["description"]] else if (length(values)) values[[1]]
      check("file", description, writing)
      return(description)
    }
    if (name %in% c("writeLines", "write.csv", "write.csv2", "write.table", "saveRDS")) {
      key <- if (name == "writeLines") "con" else "file"
      paths <- if (key %in% names(values)) values[[key]] else if (length(values) >= 2L) values[[2]]
    }
    changes <- check(deparse1(node), paths)
    if (!reads && !changes && !name %in% c("=", "<-", "{")) paths
  }
  for (node in parse(text = code, keep.source = FALSE)) visit(node)
}

check_code <- function(code, cwd, named, personal, check_workspace, r, hint = "") {
  if (personal && mentions(text_words(code), cwd, file.path(root, named), named)) stop(personal_warning(named), hint)
  removal <- r"(\b(unlink|remove|rmtree|rename|move|os\.replace|Path\([^)]*\)\.replace)\s*\()"
  mutations <- r"(\b(copy(file|tree|2)?|chmod|touch|truncate|f?write\w*|write\.\w+|file\.create|to_csv|saveRDS|save)\s*\()"
  writing <- r"(\b(open|file)\s*\([^)]*['"](?:[wax][bt+]*|r[bt]*[+][bt]*)['"]|\bcat\s*\(.*file\s*=)"
  check <- function(statement, paths, writable_connection = FALSE) {
    if (!length(paths)) return(FALSE)
    move <- grepl(removal, statement, perl = TRUE)
    changes <- writable_connection || move || grepl(mutations, statement, perl = TRUE) || grepl(writing, statement, perl = TRUE)
    if (changes && anyNA(paths)) stop("Use explicit file paths in inline R code.")
    paths <- paths[!is.na(paths)]
    if (r) check_workspace(paths, cwd)
    if (personal && mentions(paths, cwd, file.path(root, named), named)) stop(personal_warning(named), hint)
    if (changes) {
      check_change(\(folder, label) mentions(paths, cwd, folder, label) ||
                     (move && reaches(paths, cwd, folder)), named)
    }
    changes
  }
  if (r) return(inspect_r(code, check, personal, cwd, file.path(root, named)))
  statements <- strsplit(gsub("([(,])\\s*\\n", "\\1", code), "[;\\n]|[)]\\s*[|]>", perl = TRUE)[[1]]
  for (statement in statements) check(statement, quoted_paths(statement))
}

inline_script <- function(name, args) {
  if (name == "eval") return(list(text = paste(args, collapse = " "), values = list()))
  start <- if (name %in% shells) grep("^-[a-z]*c$", args)[1] + 1L else NA
  if (is.na(start) || start > length(args)) return(NULL)
  given <- tail(args, -start - 1L)
  values <- as.list(setNames(given, seq_along(given)))
  if (length(given)) values[["@"]] <- given
  list(text = args[start], values = values)
}

check_shell <- function(command, cwd, named, personal, check_workspace, known = list(), previous = character()) {
  if (is.list(command) && !is_object(command) && length(command) && all(vapply(command, is_text, logical(1)))) {
    words <- unlist(command)
    if (length(words) == 3 && basename(words[1]) %in% shells && words[2] %in% c("-c", "-lc")) {
      command <- words[3]
    } else {
      command <- paste(shQuote(words, type = "sh"), collapse = " ")
    }
  }
  if (!is_text(command) || !nzchar(trimws(command))) stop("The hook needs a shell command it can check.")
  raw <- resolved(named, root)
  parsed <- parse_shell(command)
  if (personal && length(parsed$bodies) > length(parsed$calls)) stop("Use a separate command for each input document.")
  programs <- c(previous, vapply(parsed$calls, \(call) call$name, character(1)))
  known <- modifyList(list(HOME = path.expand("~"), TMPDIR = Sys.getenv("TMPDIR", "$TMPDIR")), known)
  left <- cwd
  # The folder of the command and of each subshell around the current call, such as (cd analysis && ls).
  folders <- cwd
  for (i in seq_along(parsed$calls)) {
    call <- parsed$calls[[i]]
    folders <- head(folders, call$outer + 1L)
    folders <- c(folders, rep(tail(folders, 1), call$level + 1L - length(folders)))
    cwd <- tail(folders, 1)
    # The exceptions below hold only for words that the shell leaves as they are.
    literal <- !expands(if (call$words[1] %in% tests) call$args else call$words)
    known$PWD <- cwd
    call <- fill_call(call, known)
    known <- modifyList(known, assignments(call))
    words <- call$words
    check_workspace(words, cwd)
    name <- call$name
    language <- interpreter(name)
    args <- call$args
    if (i <= length(parsed$bodies) && !is.null(parsed$bodies[[i]]) &&
        !(call$alone && words[1] == "cat" && file_output(words, cwd))) {
      body <- parsed$bodies[[i]]
      check_workspace(quoted_paths(body), cwd)
      if (name == "apply_patch") {
        check_change(\(folder, label) any_protected(patch_paths(body), cwd, folder), named)
        if (personal && mentions(text_words(body), cwd, raw, named)) stop(personal_warning(named))
      } else {
        check_code(body, cwd, named, personal, check_workspace, language == "r",
                   paste(" Inline scripts count as reading the files they name.",
                         "Please change files with the editing tool."))
      }
    }
    if (name == "rscript" && "new_project" %in% args && "--personal-data" %in% args && "no" %in% args) {
      stop("Only the researcher can change personal_data in tools/config.json.")
    }
    if (nzchar(language)) {
      for (index in which(args %in% c("-c", "-e") & seq_along(args) < length(args))) {
        check_workspace(quoted_paths(args[index + 1L]), cwd)
        check_code(args[index + 1L], cwd, named, personal, check_workspace, language == "r")
      }
    }
    script <- inline_script(name, args)
    if (length(script)) {
      check_shell(script$text, cwd, named, personal, check_workspace, modifyList(known, script$values),
                  head(programs, length(previous) + i - 1L))
    }
    operation <- if (name == "git") git_call(args, cwd) else list(sub = "")
    if (operation$sub == "commit") operation$scope <- commit_scope(operation$rest)
    # git -C reads its paths from another folder than the redirections of the command.
    starts <- if (name == "git") unique(c(cwd, operation$cwd)) else cwd
    named_in <- \(words, target, label) any(vapply(starts, \(start) mentions(words, start, target, label), logical(1)))
    if (literal && raw_operation(words, cwd, raw)) next
    output <- file_output(tail(words, 3), cwd)
    plain <- if (output) head(words, -2) else words
    operands <- if (output) head(args, -2) else args
    if (personal) {
      search <- if (name %in% greps) search_arguments(operands, raw) else list()
      check <- words
      if (call$alone && literal && !any(plain %in% redirects)) {
        ignored <- literal_arguments(plain, search)
        if (length(ignored)) check <- words[-ignored]
        if (name == "rsync" && path_tidy(cwd) == root) {
          patterns <- sub("^--exclude=", "", words[ignored])
          search$excluded <- any(sub("/$", "", patterns) == named)
        }
      }
      if (!(literal && literal_message(words, operation)) && named_in(check, raw, named)) {
        stop(personal_warning(named), advice(parsed$calls, cwd, raw, named))
      }
      if (reaches(recursive_folders(name, operands, search, named), cwd, raw, search_depth(name, operands))) {
        stop(personal_warning(named), " Recursive searches can reach ", named, "/ from a parent folder. ",
             "Name the folders to search or add --exclude-dir=", basename(raw), " to grep.")
      }
    }
    changed <- targets(words, if (length(script)) "" else name, operands, operation$sub, cwd)
    if (i > 1L && "xargs" %in% basename(words) && changes_files(name, c(operands, "file"))) {
      changed <- c(changed, parsed$calls[[i - 1L]]$words)
    }
    if (length(changed)) {
      check_change(\(target, label) named_in(changed, target, label), named,
                   advice(parsed$calls, cwd, raw, named))
    }
    action <- if (name == "git") operation$sub else name
    if (action %in% removing || (name == "find" && changes_files(name, operands))) {
      paths <- switch(name, git = operation$rest, find = recursive_folders(name, operands, search, named), operands)
      if (action %in% moving && !any(grepl("^(-t|--target-directory)", paths))) paths <- head(paths, -1)
      start <- if (name == "git") operation$cwd else cwd
      pi_file <- pi_extension()
      if (file.exists(pi_file) && reaches(paths, start, pi_file)) stop("Do not remove the Pi extension.")
      if (reaches(paths, start, raw)) {
        stop(if (name == "find") paste0("This search reaches ", named, "/. Name the folders to search.") else
          "Do not move or remove a folder containing raw data.")
      }
    }
    if (name %in% c("cd", "pushd", "popd")) {
      target <- operands[!grepl("^-.", operands)][1]
      if (is.na(target)) target <- if (name == "cd") "~" else "-"
      # The folder in cd "$(git rev-parse --show-toplevel)" is not known, and commands start in the project.
      if (!grepl("[$`]", target)) {
        folders[length(folders)] <- if (target == "-") left else absolute(target, cwd)
        left <- cwd
      }
    }
    if (operation$sub == "commit") check_commit(operation, head(programs, length(previous) + i - 1L))
  }
}
