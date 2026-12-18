expands <- function(words) any(grepl(r"([$*?\[{}`])", words, perl = TRUE))

expand_paths <- function(word, cwd) {
  limit <- 256L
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
    if (length(pending) + length(texts) > limit) stop("Write out the paths in ", word, " before running the command.")
  }
  patterns <- texts[grepl(r"([*?\[])", texts, perl = TRUE)]
  for (pattern in patterns) {
    matches <- Sys.glob(absolute(pattern, cwd))
    if (length(matches) > limit) stop("Too many matching paths. Name the files or narrow the search.")
    texts <- c(texts, matches)
  }
  texts
}

mentions <- function(words, cwd, folder, named) {
  boundary <- word_pattern(named)
  for (word in words) {
    value <- if (startsWith(word, "-f") && nchar(word) > 2) substring(word, 3) else sub("^-[^=]*=", "", word)
    paths <- expand_paths(value, cwd)
    if (any(grepl(boundary, paths, perl = TRUE)) || any_protected(paths, cwd, folder)) return(TRUE)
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
runner <- c("Rscript", "--vanilla", "tools/run.R")

tokens <- function(command) {
  unquoted <- if (windows) r"([^ \t\r\n();<>|&'"]+)" else r"([^ \t\r\n();<>|&'"\\]++|\\[\s\S])"
  quoted <- if (windows) '"[^"]*"' else r"("(?:[^"\\]++|\\[\s\S])*+")"
  segment <- paste0("(?:'[^']*'|", quoted, "|", unquoted, ")")
  pattern <- paste0("\\G(?:[ \\t\\r]+|[();<>|&\\n]+|", segment, "++)")
  parts <- regmatches(command, gregexpr(pattern, command, perl = TRUE))[[1]]
  if (paste(parts, collapse = "") != command) stop("Check the command quoting before running it.")
  parts <- parts[!grepl("^[ \t\r]", parts)]
  for (i in grep(if (windows) "['\"]" else "['\"\\\\]", parts)) {
    pieces <- regmatches(parts[i], gregexpr(segment, parts[i], perl = TRUE))[[1]]
    for (j in seq_along(pieces)) {
      piece <- pieces[j]
      start <- substr(piece, 1, 1)
      if (start %in% c("'", '"')) {
        piece <- substr(piece, 2, nchar(piece) - 1)
        if (!windows && start == '"') piece <- gsub('\\\\(["\\\\])', "\\1", piece)
      } else if (start == "\\") {
        piece <- substring(piece, 2)
      }
      pieces[j] <- piece
    }
    parts[i] <- paste(pieces, collapse = "")
  }
  parts
}

program <- function(words, alone) {
  wrappers <- c("sudo", "env", "command", "time", "nohup", "exec", "xargs")
  keywords <- c("{", "}", "!", "if", "then", "else", "elif", "do", "while", "until")
  skip <- grepl("^[A-Za-z_]\\w*=", words) | basename(words) %in% wrappers | words %in% keywords
  i <- match(FALSE, skip, length(words) + 1L)
  list(words = words, name = if (i <= length(words)) basename(words[i]) else "", args = tail(words, -i), alone = alone)
}

commands <- function(text) {
  parts <- tokens(text)
  quoted <- grepl("`", text, fixed = TRUE) || grepl("\\\n", text, fixed = TRUE)
  depth <- 0L
  start <- 1L
  result <- list()
  for (end in c(which(grepl("^[;|&()\n]+$", parts)), length(parts) + 1L)) {
    operator <- if (end <= length(parts)) parts[end] else ""
    if (end > start) {
      words <- parts[start:(end - 1L)]
      depth <- depth + (words[1] == "{") - (words[1] == "}") + sum(words %in% c("<(", ">("))
      piped <- startsWith(operator, "|") && operator != "||"
      result[[length(result) + 1L]] <- program(words, !quoted && depth == 0L && !piped)
    }
    depth <- depth + nchar(gsub(")", "", operator, fixed = TRUE)) - nchar(gsub("(", "", operator, fixed = TRUE))
    start <- end + 1L
  }
  result
}

parse_shell <- function(command) {
  if (!grepl("<<", command, fixed = TRUE)) return(list(calls = commands(command), bodies = list()))
  lines <- strsplit(command, "\n", fixed = TRUE)[[1]]
  kept <- character()
  bodies <- list()
  marker <- r"(^(.*?[^<])<<(-?)\s*(['"])(\w+)\3((?:[\s|;&<>)].*)?)$)"
  commit <- r"(^\s*(?:[\w./ *-]+&&\s*)*git\s+commit(?:\s+-q)?\s+-F\s+-\s*$)"
  whole <- function(text) tryCatch(is.character(tokens(text)), error = \(error) FALSE)
  i <- 1L
  while (i <= length(lines)) {
    marker_parts <- regmatches(lines[i], regexec(marker, lines[i], perl = TRUE))[[1]]
    if (length(marker_parts)) before <- paste(kept, collapse = "\n")
    if (length(marker_parts) && !grepl("<<|#|\\\\", paste0(marker_parts[2], marker_parts[6])) &&
        whole(before) && whole(marker_parts[2]) && whole(marker_parts[6])) {
      rest <- tail(lines, -i)
      end <- match(marker_parts[5], if (nzchar(marker_parts[3])) sub("^\t*", "", rest) else rest)
      if (!is.na(end)) {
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
    checkout = if (has("--", ".", "--force") || grepl("f", short)) "checkout over files throws away their changes",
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
    } else if (!arg %in% c("--all", "--quiet", "--verbose", "--signoff", "--no-edit", "-S", "--gpg-sign", "--no-gpg-sign") &&
               !grepl("^(--message=|-[aqvs]+$|-[aqvs]*m)", arg)) {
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
    return(resolved(cwd, root) == root && length(files) > 0 && all(grepl("^[[:alnum:]_./ -]+$", files)) &&
           !any(startsWith(files, "-")) && all(vapply(files, \(file) inside(resolved(file, cwd), raw), logical(1))))
  }
  if (!identical(words[1:2], c("mv", "-n"))) return(FALSE)
  paths <- tail(words, if (identical(words[3], "--")) -3 else -2)
  if (length(paths) != 2 || startsWith(paths[1], "-")) return(FALSE)
  source <- absolute(paths[1], cwd)
  target <- absolute(paths[2], cwd)
  if (dir.exists(target)) target <- file.path(target, basename(source))
  if (!inside(resolved(dirname(target), cwd), raw) || any_protected(source, cwd, raw) ||
      any_protected(source, cwd, tools_dir)) return(FALSE)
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
    !any(startsWith(words[-1], "-")) && !expands(words[-1])
}

targets <- function(words, name, args, sub, cwd) {
  found <- words[which(head(words, -1) %in% writes) + 1L]
  if (name == "cp" && length(args) >= 2L) {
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
  changing <- c("rm", "rmdir", "mv", "unlink", "shred", "truncate", "chmod", "chown", "dd", "tee")
  if ((name %in% changing && !read_only(name, args)) ||
      sub %in% c("rm", "mv", "checkout", "restore", "clean", "reset", "stash") ||
      (name %in% c("sed", "perl") && any(startsWith(args, "-i")))) {
    found <- c(found, args)
  }
  found
}

pattern_options <- c("-e", "-f", "--regexp", "--file")
recursive_options <- c("--recursive", "--dereference-recursive")

search_arguments <- function(args, raw) {
  exclusions <- c("--exclude", "--exclude-dir")
  values <- c(pattern_options, exclusions, "-A", "-B", "-C", "-m", "-d", "-D", "--directories")
  ignored <- integer()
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
      if (flag %in% pattern_options) pattern <- TRUE
      if (flag %in% exclusions) {
        ignored <- c(ignored, i)
        if (flag == "--exclude-dir" && identical(value, basename(raw))) excluded <- TRUE
      }
    } else if (options && startsWith(word, "-")) {
      if (!grepl("^-[abcEFGHiIhLlnopqRrsvVwxZ]+$", word) && !word %in% recursive_options) {
        return(list(ignored = integer(), folders = c(".", args)))
      }
    } else if (!pattern) {
      ignored <- c(ignored, i)
      pattern <- TRUE
    } else {
      folders <- c(folders, word)
      options <- FALSE
    }
    i <- i + 1L
  }
  if (!length(folders)) folders <- "."
  list(ignored = ignored, folders = if (excluded) character() else folders)
}

recursive_folders <- function(name, args, search) {
  flags <- short_flags(args)
  folders <- args[!startsWith(args, "-")]
  if (name %in% greps && (grepl("[rR]", flags) ||
      any(args %in% c(recursive_options, "-d", "--directories=recurse", "--directories")))) {
    return(search$folders)
  }
  if (name == "rg" && (grepl("u", flags) || any(args %in% c("--no-ignore", "--no-ignore-vcs", "--unrestricted")))) {
    if (!any(args %in% c("--files", pattern_options))) folders <- folders[-1]
  } else if (name == "find") {
    flags <- c("-H", "-L", "-P", "-E", "-X", "-d", "-s", "-x")
    start <- match(FALSE, args %in% flags, length(args) + 1L)
    paths <- args[seq_along(args) >= start]
    end <- match(TRUE, startsWith(paths, "-") | paths %in% c("(", ")", "!"), length(paths) + 1L)
    folders <- head(paths, end - 1L)
  } else if (name != "tree" && !(name == "ls" && (grepl("R", flags) || "--recursive" %in% args))) {
    return(character())
  }
  if (length(folders)) folders else "."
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
      hints <- c(hints, paste0(" Run Rscript --vanilla tools/run.R workflow check --fingerprint FILE from the project root, ",
                              "with none of the characters $ ` * ? [ { } in the command."))
    }
  }
  if (!any_protected(cwd, root, root)) {
    hints <- c(hints, paste0(" The command runs in ", cwd, ", outside the project. Change to the project folder first."))
  }
  paste(unique(hints), collapse = "")
}

reaches <- function(folders, cwd, raw) {
  paths <- unlist(lapply(folders, expand_paths, cwd = cwd))
  parent <- \(path) inside(raw, absolute(path, cwd)) || inside(raw, resolved(path, cwd))
  any(grepl("[$`]", folders)) || any(vapply(paths, parent, logical(1)))
}

check_shell <- function(command, cwd, named, personal) {
  if (is.list(command) && !is_object(command) && length(command) && all(vapply(command, is_text, logical(1)))) {
    words <- unlist(command)
    if (length(words) == 3 && basename(words[1]) %in% c("bash", "sh", "zsh") && words[2] %in% c("-c", "-lc")) {
      command <- words[3]
    } else {
      command <- paste(shQuote(words, type = "sh"), collapse = " ")
    }
  }
  if (!is_text(command) || !nzchar(trimws(command))) stop("The hook needs a shell command it can check.")
  raw <- file.path(root, named)
  parsed <- parse_shell(command)
  if (personal && length(parsed$bodies) > length(parsed$calls)) stop("Use a separate command for each input document.")
  programs <- vapply(parsed$calls, \(call) call$name, character(1))
  for (i in seq_along(parsed$calls)) {
    call <- parsed$calls[[i]]
    words <- call$words
    name <- call$name
    args <- call$args
    if (personal && i <= length(parsed$bodies) && !is.null(parsed$bodies[[i]]) &&
        !(call$alone && words[1] == "cat" && file_output(words, cwd))) {
      body <- strsplit(parsed$bodies[[i]], r"([\s'"`(),;=\[\]{}<>|&]+)", perl = TRUE)[[1]]
      if (mentions(body[nzchar(body)], cwd, raw, named)) {
        stop(personal_warning(named), " Inline scripts count as reading the files they name. ",
             "Please change files with the editing tool.")
      }
    }
    operation <- if (name == "git") git_call(args, cwd) else list(sub = "")
    if (operation$sub == "commit") operation$scope <- commit_scope(operation$rest)
    literal <- !expands(if (words[1] %in% tests) args else words)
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
      }
      if (!(literal && literal_message(words, operation)) && mentions(check, cwd, raw, named)) {
        stop(personal_warning(named), advice(parsed$calls, cwd, raw, named))
      }
      folders <- recursive_folders(name, operands, search)
      if (reaches(folders, cwd, raw)) {
        stop(personal_warning(named), " Recursive searches can reach ", named, "/ from a parent folder. ",
             "Name the folders to search or add --exclude-dir=", basename(raw), " to grep.")
      }
    }
    changed <- targets(words, name, operands, operation$sub, cwd)
    if (length(changed)) {
      check_change(\(folder, label) mentions(changed, cwd, folder, label), named,
                   advice(parsed$calls, cwd, raw, named))
    }
    action <- if (name == "git") operation$sub else name
    if (action %in% c("mv", "rm", "rmdir")) {
      paths <- if (name == "git") operation$rest else operands
      if (action == "mv" && !any(grepl("^(-t|--target-directory)", paths))) paths <- head(paths, -1)
      if (reaches(paths, if (name == "git") operation$cwd else cwd, raw)) stop("Do not move or remove a folder containing raw data.")
    }
    if (name == "cd" && length(operands)) cwd <- absolute(tail(operands, 1), cwd)
    if (operation$sub == "commit") check_commit(operation, head(programs, i - 1L))
  }
}
