read_event <- function() {
  text <- paste(readLines("stdin", warn = FALSE, encoding = "UTF-8"), collapse = "\n")
  if (!validate(text)) stop("The hook input is not JSON.")
  event <- parse_json(text)
  if (!is_object(event)) stop("The hook input is not a JSON object.")
  if (has_null_escape(text)) {
    message("The hook input contains a null character.")
    quit(status = if (field(event, "hook_event_name") == "PreToolUse") 2L else 1L)
  }
  event
}

personal_warning <- function(raw) {
  paste0("The raw data in ", raw, "/ hold personal data. Do not open, list or print them. ",
         "Test scripts on invented examples. The researcher runs them privately and reviews the output.")
}

pi_extension <- function() file.path(root, hook_files[["pi"]])

check_change <- function(matches, raw, hint = "") {
  if (matches(file.path(root, raw), raw)) {
    stop("The raw data in ", raw, "/ are never changed, moved or deleted. Write derived data to data/ instead.", hint)
  }
  if (matches(pi_extension(), hook_files[["pi"]])) {
    stop("Only the researcher changes the Pi extension.")
  }
  if (matches(tools_dir, "tools")) {
    stop("The researcher manages tools/. Tell them what should change and why. ",
         "Only they edit tools/config.json themselves. Run project setup with --update to refresh the scripts.", hint)
  }
}

patch_paths <- function(text) {
  lines <- strsplit(text, "\n", fixed = TRUE)[[1]]
  header <- r"(^\*\*\*\s*((Add|Update|Delete)\s+File|Move\s+to):\s*)"
  move <- r"(^\*\*\*\s*Move\s+File:\s*)"
  pairs <- sub(move, "", grep(move, lines, value = TRUE))
  trimws(c(sub(header, "", grep(header, lines, value = TRUE)), unlist(strsplit(pairs, "->", fixed = TRUE))))
}

check_tool <- function(event, config, restricted, harness) {
  tool <- tolower(field(event, "tool_name"))
  tool <- switch(tool, terminal = "bash", read_file = "read", write_file = "write", patch = "apply_patch",
                 search_files = "grep", execute_code = "executecode", tool)
  given <- event[["tool_input"]]
  if (!nzchar(tool) || !is_object(given)) stop("The hook needs a tool name and its input.")
  cwd <- field(event, "cwd", root)
  named <- config$raw
  raw <- file.path(root, named)
  others <- path_tidy(unlist(event[["other_projects"]]))
  check_workspace <- function(paths, start = cwd) {
    for (folder in others) {
      if (any_protected(c(start, paths), start, folder)) stop("Open that study as a separate Hermes workspace.")
    }
  }
  if (tool %in% c("bash", "powershell", "shell", "exec_command")) {
    command <- if ("command" %in% names(given)) given[["command"]] else given[["cmd"]]
    if ("workdir" %in% names(given)) {
      if (!nonempty(given$workdir)) stop("Check the command working directory.")
      cwd <- resolved(given$workdir, cwd)
    }
    # PowerShell continues a line after a backtick.
    if (tool == "powershell" && is_text(command)) command <- gsub("`\r?\n", " ", command)
    return(check_shell(command, cwd, named, restricted, check_workspace))
  }
  if (tool %in% c("executecode", "executer")) {
    code <- field(given, "code")
    if (!nonempty(code)) stop("The hook needs the code to check.")
    check_workspace(quoted_paths(code))
    r <- tool == "executer" || tolower(field(given, "language")) == "r"
    check_code(code, cwd, named, restricted, check_workspace, r)
    return(invisible())
  }
  if (harness == "hermes" && tool == "grep" && !nonempty(given$path)) given$path <- "."
  if (tool %in% c("vision_analyze", "video_analyze", "image_generate", "video_generate", "text_to_speech")) {
    sources <- unlist(given[grep("_urls?$", names(given))], use.names = FALSE)
    files <- sub("^file://", "", trimws(sources), ignore.case = TRUE)
    files <- files[nzchar(files) & !grepl("^(https?://|data:)", files)]
    output <- field(given, "output_path")
    for (start in unique(c(cwd, field(event, "host_cwd", cwd)))) {
      check_workspace(c(files, output), start)
      if (restricted && any_protected(files, start, raw)) stop(personal_warning(named))
      if (nzchar(output)) check_change(\(folder, label) any_protected(output, start, folder), named)
    }
    return(invisible())
  }
  keys <- c("file_path", "path", "filePath", "notebook_path")
  files <- vapply(keys, \(key) field(given, key), character(1))
  if (tool == "apply_patch") {
    for (value in given) if (is_text(value)) files <- c(files, patch_paths(value))
  }
  paths <- files[nzchar(files)]
  check_workspace(paths)
  writing <- tool %in% c("edit", "write", "multiedit", "notebookedit", "apply_patch")
  if ((writing || tool == "read") && !length(paths)) stop("The hook could not determine the file path.")
  if (writing) {
    check_change(\(folder, label) any_protected(paths, cwd, folder), named)
  } else if (restricted && tool %in% c("read", "ls", "grep", "glob", "search", "find")) {
    start <- if (length(paths)) absolute(paths[1], cwd) else cwd
    # Glob starts in the folders before the first wildcard of its pattern.
    if (tool == "glob") start <- absolute(sub("[^/]*([*?{\\[].*)?$", "", field(given, "pattern")), start)
    # The search tools of Posit Assistant, in lower case, skip files that Git ignores unless they are asked for.
    searching <- if (harness == "posit-assistant" && tool %in% c("grep", "search")) {
      isTRUE(given[["includeGitignored"]]) || !raw_ignored(named)
    } else tool %in% c("grep", "glob", "find")
    if (any_protected(c(paths, start), cwd, raw) || any_protected(cwd, root, raw) || (searching && reaches(start, cwd, raw))) {
      stop(personal_warning(named), " Search a specific source folder.")
    }
    patterns <- as.character(unlist(given[c("glob", "includePatterns")]))
    # A leading ! leaves files out. A leading **/ adds no folder to the one searched.
    patterns <- sub("^([*][*]/)+", "", patterns[nzchar(patterns) & !startsWith(patterns, "!")])
    if (mentions(patterns, start, raw, named)) stop(personal_warning(named))
  }
}

hook <- function(args, event) {
  if (length(args) != 1L || !args %in% names(harnesses)) stop("Usage: hook ", paste(names(harnesses), collapse = " | "))
  config <- load_config()
  session <- field(event, "session_id")
  tool <- harnesses[[args]]
  name <- field(event, "hook_event_name")
  restricted <- config$personal_data
  if (args == "pi" && restricted) {
    keys <- c("session_id", "provider", "model", "api", "endpoint")
    endpoint <- field(event, "endpoint")
    local_url <- r"(^https?://(?:localhost|127\.0\.0\.1|\[::1\])(?::([0-9]{1,5}))?(?:/[^\s?#]*)?\z)"
    parts <- regmatches(endpoint, regexec(local_url, endpoint, perl = TRUE, ignore.case = TRUE))[[1]]
    eligible <- all(vapply(event[keys], nonempty, logical(1))) && length(parts) > 0L &&
      (!nzchar(parts[2]) || (as.integer(parts[2]) > 0L && as.integer(parts[2]) <= 65535L))
    if (name == "LocalAccess") {
      if (eligible) cat("Allow read-only analysis of personal data in ", config$raw, "/?", sep = "")
      return(invisible())
    }
    approval <- event[["local_approval"]]
    restricted <- !(eligible && is_object(approval) && identical(approval[keys], event[keys]))
  }
  purpose <- paste0('Rscript --vanilla tools/run.R ai_log purpose "..." --session ', session, ' --tool "', tool, '"')
  log_start <- function(only_new) {
    record(session, field(event, "model"), tool = tool, skill_version = field(config, "skill_version"),
           only_new = only_new)
  }
  if (name == "PreToolUse") {
    check_tool(event, config, restricted, args)
    # The call has passed its checks. A damaged log must not refuse the call that repairs it. It still stops a commit.
    tryCatch(if (nzchar(session) && !length(session_rows(read_log(), session, tool))) log_start(TRUE),
             error = \(error) message(conditionMessage(error)))
    return(invisible())
  } else if (name == "Stop") {
    details <- session_details(args, event, session)
    row <- record(session, details$models, tool = tool, tool_version = details$version)
    if (nzchar(row$purpose) || isTRUE(event[["stop_hook_active"]])) return(invisible())
    changed <- git(c("status", "--porcelain", "--", ".", paste0(":(exclude)", log_name)))
    if (nzchar(changed$stdout)) {
      reason <- paste0("Record what this session was for in ", log_name, " with ", purpose,
                       ". Then finish your answer.")
      cat(toJSON(list(decision = "block", reason = reason), auto_unbox = TRUE), "\n")
    }
    return(invisible())
  } else if (name != "SessionStart") {
    return(invisible())
  }
  if (!nonempty(session) && args == "hermes") stop("Hermes did not supply a session ID.")
  log_start(FALSE)
  protect(file.path(root, config$raw))
  cat("This project uses linguistics-agents ", field(config, "skill_version"),
      ". Read AGENTS.md before you start and use the skill if installed.\n",
      "Record the purpose of this session before finishing with ", purpose, "\n",
      "The raw data in ", config$raw, "/ are read-only. ",
      if (restricted) personal_warning(config$raw) else if (config$personal_data)
        "The researcher approved local analysis for this session only. Keep personal data out of shared output." else "",
      "\n",
      "Propose analytic decisions to the researcher and record agreed decisions in decisions.md.\n",
      "Commit only with the researcher's agreement. Run git commit on its own so tools/check_project.R ",
      "can check staged files.\n", sep = "")
}
