read_event <- function() {
  text <- read_text("stdin")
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

check_tool <- function(event, config) {
  tool <- field(event, "tool_name")
  given <- event[["tool_input"]]
  if (!nzchar(tool) || !is_object(given)) stop("The hook needs a tool name and its input.")
  cwd <- field(event, "cwd", root)
  named <- config$raw
  raw <- file.path(root, named)
  if (tool %in% c("Bash", "bash", "shell", "exec_command")) {
    command <- if ("command" %in% names(given)) given[["command"]] else given[["cmd"]]
    if ("workdir" %in% names(given)) {
      if (!nonempty(given$workdir)) stop("Check the command working directory.")
      cwd <- resolved(given$workdir, cwd)
    }
    return(check_shell(command, cwd, named, config$personal_data))
  }
  keys <- c("file_path", "path", "filePath", "notebook_path")
  files <- vapply(keys, \(key) field(given, key), character(1))
  patch <- "^\\*\\*\\* (Add File|Update File|Delete File|Move to): "
  for (value in given) {
    if (!is_text(value)) next
    lines <- strsplit(value, "\n", fixed = TRUE)[[1]]
    files <- c(files, trimws(sub(patch, "", grep(patch, lines, value = TRUE))))
  }
  paths <- files[nzchar(files)]
  writing <- tool %in% c("Edit", "Write", "MultiEdit", "NotebookEdit", "edit", "write", "apply_patch")
  if ((writing || tolower(tool) == "read") && !length(paths)) stop("The hook could not determine the file path.")
  if (writing) {
    check_change(\(folder, label) any_protected(paths, cwd, folder), named)
  } else if (config$personal_data && tolower(tool) %in% c("read", "grep", "glob")) {
    pattern <- field(given, if (tolower(tool) == "glob") "pattern" else "glob")
    start <- if (length(paths)) absolute(paths[1], cwd) else cwd
    if (any_protected(paths, cwd, raw)) stop(personal_warning(named))
    if (nzchar(pattern) && mentions(pattern, start, raw, named)) stop(personal_warning(named))
  }
}

hook <- function(args, event) {
  if (length(args) != 1L || !args %in% names(harnesses)) stop("Usage: hook ", paste(names(harnesses), collapse = " | "))
  config <- load_config()
  session <- field(event, "session_id")
  tool <- harnesses[[args]]
  name <- field(event, "hook_event_name")
  purpose <- paste0('Rscript --vanilla tools/run.R ai_log purpose "..." --session ', session)
  if (name == "PreToolUse") {
    check_tool(event, config)
    if (!nzchar(session)) return(invisible())
    rows <- read_log()
    if (session %in% rows$session) return(invisible())
  } else if (name == "SessionStart") {
    rows <- read_log()
  } else if (name == "Stop") {
    details <- session_details(args, event, session)
    row <- record(read_log(), session, details$models, tool = tool, tool_version = details$version)
    if (nzchar(row$purpose) || isTRUE(event[["stop_hook_active"]])) return(invisible())
    changed <- git(c("status", "--porcelain", "--", ".", paste0(":(exclude)", log_name)))
    if (nzchar(changed$stdout)) {
      reason <- paste0("Record what this session was for in ", log_name, " with ", purpose, ". Then finish your answer.")
      cat(toJSON(list(decision = "block", reason = reason), auto_unbox = TRUE), "\n")
    }
    return(invisible())
  } else {
    return(invisible())
  }
  record(rows, session, field(event, "model"), tool = tool, skill_version = field(config, "skill_version"))
  if (name != "SessionStart") return(invisible())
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
