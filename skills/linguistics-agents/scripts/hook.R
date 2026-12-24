# The hooks of Claude Code, Codex and Posit Assistant. They log sessions and refuse tool calls that change raw data or
# tools/, or that open raw personal data. They catch common mistakes and do not isolate the data.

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

check_change <- function(matches, raw, hint = "") {
  if (matches(file.path(root, raw), raw)) {
    stop("The raw data in ", raw, "/ are never changed, moved or deleted. Write derived data to data/ instead.", hint)
  }
  if (matches(tools_dir, "tools")) {
    stop("The researcher manages tools/. Tell them what should change and why. ",
         "Only they edit tools/config.json themselves. Run project setup with --update to refresh the scripts.", hint)
  }
}

patch_paths <- function(text) {
  header <- "^\\*\\*\\* (Add File|Update File|Delete File|Move to): "
  trimws(sub(header, "", grep(header, strsplit(text, "\n", fixed = TRUE)[[1]], value = TRUE)))
}

check_tool <- function(event, config) {
  # The same tool is called Bash in Claude Code and bash in Posit Assistant.
  tool <- tolower(field(event, "tool_name"))
  given <- event[["tool_input"]]
  if (!nzchar(tool) || !is_object(given)) stop("The hook needs a tool name and its input.")
  cwd <- field(event, "cwd", root)
  named <- config$raw
  raw <- file.path(root, named)
  if (tool %in% c("bash", "powershell", "shell", "exec_command")) {
    command <- if ("command" %in% names(given)) given[["command"]] else given[["cmd"]]
    if ("workdir" %in% names(given)) {
      if (!nonempty(given$workdir)) stop("Check the command working directory.")
      cwd <- resolved(given$workdir, cwd)
    }
    # PowerShell continues a line after a backtick.
    if (tool == "powershell" && is_text(command)) command <- gsub("`\r?\n", " ", command)
    return(check_shell(command, cwd, named, config$personal_data))
  }
  if (tool %in% c("executecode", "executer")) {
    if (config$personal_data) check_text(field(given, "code"), cwd, raw, named)
    return(invisible())
  }
  keys <- c("file_path", "path", "filePath", "notebook_path")
  files <- vapply(keys, \(key) field(given, key), character(1))
  for (value in given) if (is_text(value)) files <- c(files, patch_paths(value))
  paths <- files[nzchar(files)]
  writing <- tool %in% c("edit", "write", "multiedit", "notebookedit", "apply_patch")
  if ((writing || tool == "read") && !length(paths)) stop("The hook could not determine the file path.")
  if (writing) {
    check_change(\(folder, label) any_protected(paths, cwd, folder), named)
  } else if (config$personal_data && tool %in% c("read", "ls", "grep", "glob", "search")) {
    start <- if (length(paths)) absolute(paths[1], cwd) else cwd
    # Glob starts in the folders before the first wildcard of its pattern.
    if (tool == "glob") start <- absolute(sub("[^/]*([*?{\\[].*)?$", "", field(given, "pattern")), start)
    # The search tools of Posit Assistant, in lower case, skip files that Git ignores unless they are asked for.
    searching <- if (field(event, "tool_name") %in% c("grep", "search")) isTRUE(given[["includeGitignored"]]) else
      tool %in% c("grep", "glob")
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
  purpose <- paste0('Rscript --vanilla tools/run.R ai_log purpose "..." --session ', session)
  log_start <- function(only_new) {
    record(session, field(event, "model"), tool = tool, skill_version = field(config, "skill_version"),
           only_new = only_new)
  }
  if (name == "PreToolUse") {
    check_tool(event, config)
    # The call has passed its checks. A damaged log must not refuse the call that repairs it. It still stops a commit.
    tryCatch(if (nzchar(session) && !session %in% read_log()$session) log_start(TRUE),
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
  log_start(FALSE)
  protect(file.path(root, config$raw))
  cat("This project uses linguistics-agents ", field(config, "skill_version"),
      ". Read AGENTS.md before you start and use the skill if installed.\n",
      "Record the purpose of this session before finishing with ", purpose, "\n",
      "The raw data in ", config$raw, "/ are read-only. ",
      if (config$personal_data) personal_warning(config$raw) else "", "\n",
      "Propose analytic decisions to the researcher and record agreed decisions in decisions.md.\n",
      "Commit only with the researcher's agreement. Run git commit on its own so tools/check_project.R ",
      "can check staged files.\n", sep = "")
}
