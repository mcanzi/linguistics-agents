library(fs)
library(jsonlite)

invisible(compiler::enableJIT(0))
script <- grep("^--file=", commandArgs(), value = TRUE)[1]
script <- gsub("~+~", " ", sub("^--file=", "", script), fixed = TRUE)
scripts <- dirname(normalizePath(script, winslash = "/", mustWork = TRUE))
source(file.path(scripts, "common.R"))
args <- commandArgs(trailingOnly = TRUE)
command <- args[1]
args <- args[-1]
status <- 1L
tryCatch({
  if (!is_text(command)) stop("Supply a project command.")
  if (command == "hook") {
    source(file.path(scripts, "hook.R"))
    event <- read_event()
    if (field(event, "hook_event_name") == "PreToolUse") status <- 2L
  }
  if (command == "new_project") {
    source(file.path(scripts, "new_project.R"))
    options <- setup_options(args)
    root <- resolved(options$folder, getwd())
  } else {
    root <- dirname(scripts)
  }
  tools_dir <- file.path(root, "tools")
  modules <- switch(command,
    new_project = c("ai_log", "study", "evidence"),
    workflow = c("ai_log", "study", "evidence", "workflow", "anonymous"),
    hook = c("ai_log", "shell"),
    ai_log = "ai_log",
    check_project = "ai_log",
    references = "references",
    stop("Choose new_project, workflow, hook, ai_log, check_project or references.")
  )
  if (command %in% c("hook", "workflow", "check_project")) {
    modules <- c(modules, "dependencies", "dictionary", "check_project")
  }
  for (module in modules) source(file.path(scripts, paste0(module, ".R")))
  switch(command,
    new_project = setup(options),
    workflow = workflow(args),
    hook = hook(args, event),
    ai_log = log_command(args),
    check_project = check_project(args),
    references = references(args)
  )
}, error = \(error) {
  message(conditionMessage(error))
  quit(status = status)
})
