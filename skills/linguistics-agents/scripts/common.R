# Paths, settings, JSON and CSV reading and Git calls shared by the other scripts.

windows <- .Platform$OS.type == "windows"
config_name <- "tools/config.json"
dictionary_name <- "data/data-dict.yaml"
decisions_name <- "decisions.md"
raw_default <- "data/raw"
hook_files <- c("claude-code" = ".claude/settings.json", codex = ".codex/hooks.json",
                "posit-assistant" = ".posit/assistant/settings.json", pi = ".pi/extensions/linguistics-agents.js")
tool_files <- paste0(c("run", "common", "ai_log", "hook", "shell", "check_project", "dependencies", "dictionary",
                       "study", "evidence", "workflow", "restore", "anonymous", "references"), ".R")
tool_paths <- file.path("tools", tool_files)
harnesses <- c("claude-code" = "Claude Code", codex = "Codex", "posit-assistant" = "Posit Assistant",
               pi = "Pi", hermes = "Hermes Agent")

pi_checksum <- function(text) digest::digest(enc2utf8(text), algo = "sha256", serialize = FALSE)

managed_pi <- function(path, config) {
  is_file(path) && identical(pi_checksum(read_text(path)), config[["pi_checksum"]])
}

is_text <- function(x) is.character(x) && length(x) == 1L && !is.na(x)

is_object <- function(x) is.list(x) && !is.null(names(x))

field <- function(x, key, default = "") {
  if (is_object(x) && is_text(x[[key]]) && nzchar(x[[key]])) x[[key]] else default
}

read_lines <- function(path) {
  bytes <- read_bytes(path)
  if (as.raw(0) %in% bytes) stop("Unexpected null byte in ", basename(path), ".")
  stream <- rawConnection(bytes)
  on.exit(close(stream))
  readLines(stream, encoding = "UTF-8", warn = FALSE)
}

read_text <- function(path) paste(read_lines(path), collapse = "\n")

read_bytes <- function(path) readBin(path, "raw", n = file.size(path))

has_null_escape <- function(text) {
  grepl("\\u0000", gsub("\\\\", "", text, fixed = TRUE), fixed = TRUE)
}

# A change to a linked file would also change the file outside the project.
check_regular <- function(paths, info = file_info(paths)) {
  invalid <- info$type != "file" | info$hard_links != 1
  if (any(invalid)) stop("Use a regular file without links for ", basename(paths[which(invalid)[1]]))
  info$permissions
}

project_path <- function(name, folder = root) {
  if (!is_text(name) || !nzchar(name) || grepl(r"([\\:]|(^|/)(\.{1,2}|\.git|)(/|$))", name, ignore.case = TRUE)) {
    stop("Use relative project paths with forward slashes.")
  }
  path <- folder
  for (part in strsplit(name, "/", fixed = TRUE)[[1]]) {
    if (file.exists(path) && !dir.exists(path)) stop("Expected a folder at ", path, ".")
    path <- file.path(path, part)
    if (is_link(path)) stop("Use project paths without links for ", name)
  }
  if (file.exists(path) && !dir.exists(path)) check_regular(path)
  path
}

# parse_json() accepts repeated keys, and two different values of personal_data would leave the setting unclear.
distinct_keys <- function(x, path) {
  if (!is.list(x)) return(invisible())
  repeated <- anyDuplicated(names(x))
  if (repeated) stop("Repeated key in ", basename(path), ": ", names(x)[repeated])
  for (item in x) distinct_keys(item, path)
}

read_json_file <- function(path) {
  text <- read_text(path)
  if (has_null_escape(text) || !validate(text)) stop(path, " is not valid JSON.")
  value <- parse_json(text)
  distinct_keys(value, path)
  value
}

json_text <- function(value) {
  encode <- function(x) {
    if (!is.list(x)) return(as.character(toJSON(x, auto_unbox = TRUE, null = "null", digits = NA)))
    items <- vapply(x, encode, character(1))
    if (is_array(x)) return(paste0("[", paste(items, collapse = ","), "]"))
    if (!length(items)) return("{}")
    keys <- vapply(names(x), encode, character(1))
    paste0("{", paste(keys, items, sep = ":", collapse = ","), "}")
  }
  trimws(as.character(prettify(encode(value), indent = 2)))
}

is_array <- function(x) is.list(x) && is.null(names(x))

valid_list <- function(x, valid) is_array(x) && all(vapply(x, valid, logical(1)))

load_config <- function(folder = root) {
  path <- project_path(config_name, folder)
  if (!file.exists(path)) stop(path, " is missing. Run the project setup again.")
  config <- read_json_file(path)
  raw <- sub("/+$", "", field(config, "raw"))
  if (!nzchar(raw)) stop("Set the raw folder in ", path)
  if (grepl("^(data$|([.]git|tools|[.]claude|[.]codex|[.]posit|[.]pi)(/|$))", raw, ignore.case = TRUE)) {
    stop("Choose a raw folder separate from project settings and derived data.")
  }
  folder <- project_path(raw, folder)
  if (file.exists(folder) && !dir.exists(folder)) stop("Choose a raw folder in ", path)
  config$raw <- raw
  defaults <- list(harnesses = list(), language = "r", personal_data = TRUE, reviewed = list(), max_file_mb = 50)
  missing <- setdiff(names(defaults), names(config))
  config[missing] <- defaults[missing]
  if (!valid_list(config$harnesses, \(x) is_text(x) && x %in% names(harnesses)) ||
      !is_text(config$language) || !config$language %in% c("r", "python", "both")) {
    stop("Check harnesses and language in ", path)
  }
  if (!isTRUE(config$personal_data) && !isFALSE(config$personal_data)) stop("Check personal_data in ", path)
  if (!valid_list(config$reviewed, \(x) is_text(x) && nzchar(trimws(x)))) stop("Check reviewed in ", path)
  limit <- config$max_file_mb
  if (!is.numeric(limit) || length(limit) != 1L || !is.finite(limit) || limit <= 0) stop("Check max_file_mb in ", path)
  config
}

writable <- function(mode) bitwAnd(mode, as.octmode("0222")) != 0L

protect <- function(folder) {
  if (!dir.exists(folder)) return(invisible())
  info <- dir_info(folder, all = TRUE, recurse = TRUE)
  files <- info[!info$type %in% c("symlink", "directory"), ]
  mode <- check_regular(files$path, files)
  changes <- files$path[writable(mode)]
  if (length(changes)) {
    check_regular(changes)
    file_chmod(changes, "a-w")
  }
}

# fs stops at paths longer than a disk allows, and a long text in a command can look like one.
shorten <- function(path) {
  long <- nchar(path, "bytes") > 250L
  path[long] <- vapply(strsplit(path[long], "/", fixed = TRUE), \(parts) {
    kept <- parts[1]
    for (part in parts[-1]) {
      kept <- if (part == "..") head(kept, max(1L, length(kept) - 1L)) else if (part == ".") kept else c(kept, part)
    }
    paste(kept, collapse = "/")
  }, character(1))
  path
}

with_folder <- function(path, cwd) {
  if (windows) path <- sub("^/((cygdrive|mnt)/)?([A-Za-z])(/|$)", "\\3:/", path)
  home <- startsWith(path, "~")
  path[home] <- path.expand(path[home])
  path <- as.character(path_tidy(path))
  relative <- !is_absolute_path(path)
  path[relative] <- paste(sub("/$", "", cwd), path[relative], sep = "/")
  path
}

absolute <- function(path, cwd) {
  path <- shorten(with_folder(path, path_abs(cwd)))
  long <- nchar(path, "bytes") > 250L
  path[!long] <- path_norm(path[!long])
  path
}

# The real path of a file, also when its last folders do not exist yet.
resolved <- function(path, cwd) {
  path <- with_folder(path, path_tidy(cwd))
  suffix <- character()
  # fs stops at names longer than a disk allows and in closed folders. The project holds no link of either kind.
  broken <- \(path) tryCatch(is_link(path), error = \(error) FALSE)
  while (!file.exists(path)) {
    if (broken(path)) stop("Check the broken link at ", path)
    parent <- sub("[^/]+$", "", path)
    if (!grepl("^([A-Za-z]:)?/+$", parent)) parent <- sub("/$", "", parent)
    if (parent == path) stop("Cannot resolve ", path)
    suffix <- c(sub(".*/", "", path), suffix)
    path <- parent
  }
  absolute(paste(c(path_real(path), suffix), collapse = "/"), cwd)
}

path_key <- function(path) {
  path <- tolower(path)
  if (any(nchar(path, "bytes") != nchar(path))) stringi::stri_trans_nfc(path) else path
}

# The same folder can have different letter case and Unicode spellings.
inside <- function(path, folder, ignore_case = TRUE) {
  if (ignore_case) {
    path <- path_key(path)
    folder <- path_key(folder)
  }
  path == folder | startsWith(path, paste0(sub("/$", "", folder), "/"))
}

any_protected <- function(paths, cwd, folder) {
  any(inside(absolute(paths, cwd), folder)) ||
    any(vapply(paths, \(path) inside(resolved(path, cwd), folder), logical(1)))
}

read_table <- function(path, header = TRUE) {
  text <- read_text(path)
  field_pattern <- r"((?:"(?:[^"]++|"")*+"|[^",\n]*+))"
  pattern <- paste0("\\A", field_pattern, "(?:[,\n]", field_pattern, ")*+\\z")
  if (!nzchar(text) || !grepl(pattern, text, perl = TRUE)) stop("Check the CSV fields in ", basename(path), ".")
  # read.csv can split an overlong record into separate rows. A quoted newline has an NA count.
  stream <- textConnection(text)
  widths <- tryCatch(count.fields(stream, sep = ",", quote = '"', comment.char = "", blank.lines.skip = FALSE),
                     finally = close(stream))
  if (length(unique(pmax(widths[!is.na(widths)], 1L))) != 1L) stop("Check the columns in ", basename(path), ".")
  tryCatch(read.csv(text = text, header = header, colClasses = "character", na.strings = NULL, check.names = FALSE,
                    fill = FALSE, blank.lines.skip = FALSE, row.names = NULL),
           error = \(error) stop("Check the columns in ", basename(path), "."))
}

git <- function(args, folder = root, check = TRUE, ...) {
  if (!nzchar(Sys.which("git"))) stop("git is not installed. Install Git before setting up the project.")
  result <- processx::run("git", args, wd = folder, encoding = "UTF-8", env = c("current", LC_ALL = "C"),
                          error_on_status = FALSE, ...)
  if (check && result$status != 0L) stop("git failed. ", trimws(result$stderr))
  result
}

git_entries <- function(args) {
  path <- tempfile()
  on.exit(if (file.exists(path)) file_delete(path))
  git(c(args, "-z"), stdout = path)
  bytes <- read_bytes(path)
  if (!length(bytes)) return(character())
  ends <- which(bytes == as.raw(0))
  starts <- c(1L, head(ends, -1) + 1L)
  vapply(seq_along(ends), \(i) rawToChar(bytes[starts[i]:(ends[i] - 1L)]), character(1))
}

git_root <- function(folder) {
  result <- git(c("rev-parse", "--show-toplevel"), folder, check = FALSE)
  if (result$status == 0L) return(as.character(path_real(trimws(result$stdout))))
  if (startsWith(result$stderr, "fatal: not a git repository (")) return("")
  stop(trimws(result$stderr))
}

raw_ignored <- function(raw) {
  # Search tools can match ignore rules by case even on a case-insensitive disk.
  path <- file.path(root, raw)
  if (dir.exists(path)) raw <- path_rel(path_real(path), root)
  git(c("-c", "core.ignoreCase=false", "check-ignore", "--no-index", "-q", "--", paste0(raw, "/")),
      check = FALSE)$status == 0L
}

raw_checks <- function(config) {
  raw <- paste0(config$raw, "/")
  tracked <- git(c("ls-files", "--", paste0(":(icase,literal)", raw)))$stdout
  c(if (!raw_ignored(config$raw)) paste0(raw, " is not ignored. Add /", raw, " to .gitignore before adding data."),
    if (nzchar(tracked)) paste0(raw, " already contains tracked files. Review them before sharing."))
}

managed_hook <- function(handler, harness, legacy = FALSE) {
  command <- field(handler, "command")
  project <- switch(harness, "claude-code" = "$CLAUDE_PROJECT_DIR", "posit-assistant" = "$PA_PROJECT_DIR",
                    codex = "$(git rev-parse --show-toplevel)")
  matches <- function(program, script) {
    grepl(paste0('^(?:[^"\\s]+/)?', program, ' "\\Q', project, '/tools/', script, ' ', harness, '\\E$'),
          command, perl = TRUE)
  }
  matches("Rscript(?:[.]exe)? --vanilla", "run.R\" hook") ||
    (legacy && matches("(?:python[0-9.]*(?:[.]exe)?|py(?:[.]exe)? -3)", 'hook.py"'))
}

hook_groups <- function(hooks, event, path) {
  if (!is_object(hooks)) stop("Check the hooks object in ", path, ".")
  if (!event %in% names(hooks)) return(list())
  groups <- hooks[[event]]
  if (!valid_list(groups, \(x) is_object(x) && valid_list(x[["hooks"]], is_object))) {
    stop("Check the ", event, " hook groups in ", path, ".")
  }
  groups
}

options_for <- function(args, values = character(), switches = character(), multiple = character()) {
  options <- list(files = character())
  i <- 1L
  while (i <= length(args)) {
    arg <- args[i]
    key <- sub("^--", "", arg)
    if (!startsWith(arg, "-")) {
      options$files <- c(options$files, arg)
    } else if (arg == paste0("--", key) && key %in% switches) {
      options[[key]] <- TRUE
    } else if (arg == paste0("--", key) && key %in% values) {
      if (i == length(args) || startsWith(args[i + 1L], "--")) stop("Supply a value for ", arg, ".")
      if (!key %in% multiple && key %in% names(options)) stop("Use ", arg, " only once.")
      i <- i + 1L
      options[[key]] <- c(options[[key]], args[i])
    } else {
      stop("Unknown option ", arg, ".")
    }

    i <- i + 1L
  }
  options
}

issues_found <- function(issues, success) {
  if (length(issues)) {
    cat(paste0("- ", unique(issues)), sep = "\n")
    quit(status = 1L)
  }
  cat(success, "\n", sep = "")
}

nonempty <- function(x) is_text(x) && nzchar(trimws(x))

valid_date <- function(text) {
  parsed <- as.Date(text, format = "%Y-%m-%d")
  !is.na(parsed) & format(parsed) == text
}

replace_matches <- function(text, pattern, replacement) {
  locations <- gregexpr(pattern, text, perl = TRUE)
  matches <- regmatches(text, locations)[[1]]
  regmatches(text, locations) <- list(vapply(matches, replacement, character(1)))
  text
}

literal_pattern <- function(text) paste0("\\Q", gsub("\\E", "\\E\\\\E\\Q", text, fixed = TRUE), "\\E")

word_pattern <- function(text) paste0("(?<![\\w.-])", literal_pattern(text), "(?![\\w.-])")
