# Previews, checks, reproduces and archives a study described by study.json.

setup_steps <- function(plan) {
  steps <- list()
  if ("renv.lock" %in% plan$files) steps[["renv restore"]] <- c("Rscript", "--vanilla", file.path(scripts, "restore.R"))
  if ("uv.lock" %in% plan$files) steps[["uv sync --locked"]] <- c("uv", "sync", "--locked")
  steps
}

doctor <- function(config) {
  repository <- file.exists(file.path(root, ".git"))
  issues <- if (repository) raw_checks(config) else character()
  cat("R", as.character(getRversion()), "\n")
  if (repository && !nzchar(trimws(git("remote")$stdout))) {
    cat("No Git remote. The history exists only on this computer. Back up the project folder.\n")
  }
  for (name in tool_paths) {
    if (!is_file(project_path(name))) issues <- c(issues, paste("Missing", name, "Run setup with --update."))
  }
  selected <- if (repository) unlist(config$harnesses)
  sessions <- read_log()
  if (!length(selected)) cat("No hooks requested. Log sessions manually.\n")
  for (harness in selected) {
    days <- sessions$date[sessions$tool == harnesses[[harness]] & nzchar(sessions$session)]
    latest <- "No session ID logged yet."
    if (length(days)) latest <- paste0("Last logged session dated ", tail(days, 1), ".")
    if (harness == "hermes") {
      cat("hermes requested.", latest, "Verify the profile plugin and trusted folder in a new session.\n")
      next
    }
    path <- project_path(hook_files[[harness]])
    complete <- FALSE
    if (harness == "pi") {
      complete <- managed_pi(path, config)
    } else if (is_file(path)) {
      settings <- read_json_file(path)
      installed <- function(event) {
        groups <- hook_groups(settings[["hooks"]], event, path)
        any(vapply(groups, \(group) any(vapply(group$hooks, managed_hook, logical(1), harness = harness)), logical(1)))
      }
      complete <- is_object(settings) && is_object(settings[["hooks"]]) &&
        all(vapply(c("SessionStart", "PreToolUse", "Stop"), installed, logical(1)))
    }
    if (!complete) {
      issues <- c(issues, paste("Check", hook_files[[harness]], "or run setup with --update."))
      next
    }
    cat(harness, "configured.", latest, "Confirm the current session ID at startup.\n")
  }
  if (is_file(project_path(plan_name))) {
    plan <- read_plan(config)
    issues <- c(issues, dependencies(root, plan$files, plan$steps))
    programs <- vapply(c(plan$steps, setup_steps(plan)), \(step) step[[1]], character(1))
    if ("uv.lock" %in% plan$files) programs <- setdiff(programs, c("python", "python3"))
  } else {
    cat("No study.json yet. Add one before reproducing results.\n")
    programs <- c(if (config$language != "python") "Rscript", if (config$language != "r") "uv")
  }
  for (program in sort(unique(programs))) {
    if (!nzchar(Sys.which(program))) {
      issues <- c(issues, paste("Missing executable:", program))
    } else if (program == "Rscript" && !requireNamespace("renv", quietly = TRUE)) {
      issues <- c(issues, "Install renv in R.")
    }
  }

  issues
}

review_files <- function(plan, config) {
  files <- unique(c(study_files(plan), "LICENSE", log_name, config_name, tool_paths))
  files[!vapply(files, \(name) inside(project_path(name), file.path(root, config$raw)), logical(1))]
}

verify <- function(plan, config) {
  files <- review_files(plan, config)
  repository <- file.exists(file.path(root, ".git"))
  issues <- if (repository) problems("all", files) else character()
  for (name in c(plan$files, vapply(plan$results, \(x) x$path, character(1)))) {
    path <- project_path(name)
    if (!is_file(path) || !file.size(path)) issues <- c(issues, paste("Missing or empty file:", name))
  }
  for (name in names(plan$inputs)) {
    path <- project_path(name)
    if (!is_file(path)) {
      issues <- c(issues, paste0("Missing input: ", name, ". Follow the access instructions in README.md."))
    } else if (checksum(path) != plan$inputs[[name]]$sha256) {
      issues <- c(issues, paste("Checksum mismatch:", name))
    }
  }
  if (!repository && !length(issues)) {
    present <- files[is_file(file.path(root, files))]
    issues <- inspect_files(root, config, present, present)
  }
  if (!length(issues)) issues <- dependencies(root, plan$files, plan$steps)
  path <- project_path(decisions_name)
  record <- if (is_file(path)) trimws(read_text(path)) else ""
  if (!nzchar(record) || endsWith(record, "---|")) issues <- c(issues, "Record analytic decisions in decisions.md.")
  if (length(issues)) return(issues)
  for (result in plan$results) {
    columns <- names(result[["atol"]])
    if (!length(columns)) next
    header <- table_headers(project_path(result$path))[[1]]
    for (column in columns) {
      if (sum(header == column) != 1L) stop(result$path, " needs exactly one column named ", column, " for atol.")
    }
  }
  c(registration(plan, strsplit(record, "\n", fixed = TRUE)[[1]]), manuscript(plan, root))
}

example_inputs <- function(plan, config) {
  if (!"example_inputs" %in% names(config)) return(character())
  known <- config$example_inputs
  if (!is_object(known)) stop("Check example_inputs in ", config_name, ".")
  if (config$personal_data) return(character())
  files <- names(plan$inputs)
  files[vapply(files, \(name) identical(known[[name]], plan$inputs[[name]]$sha256), logical(1))]
}

run_step <- function(command, folder, env, label, private) {
  cat("Running", label, "\n")
  stream <- if (private) NULL else ""
  result <- processx::run(command[1], command[-1], wd = folder, env = env, stdout = stream, stderr = stream,
                          error_on_status = FALSE)
  if (result$status != 0L) {
    stop(label, " failed with status ", result$status, ". No results verified.",
         if (private) " Review this step locally outside the agent.")
  }
}

remove_copy <- function(folder) {
  sandbox <- file.path(folder, "renv", "sandbox")
  if (dir.exists(sandbox) && !is_link(file.path(folder, "renv")) && !is_link(sandbox)) {
    # renv makes its sandbox read-only. Linked folders keep their permissions, because they lie outside the copy.
    dirs <- c(sandbox, dir_ls(sandbox, recurse = TRUE, all = TRUE, type = "directory"))
    file_chmod(dirs[!is_link(dirs)], "u+w")
  }
  dir_delete(folder)
}

reproduce <- function(plan, config) {
  folder <- as.character(path_real(dir_create(tempfile())))
  on.exit(remove_copy(folder))
  for (name in c(plan$files, names(plan$inputs))) {
    destination <- project_path(name, folder)
    dir_create(dirname(destination))
    file_copy(project_path(name), destination)
  }
  for (result in plan$results) dir_create(dirname(project_path(result$path, folder)))
  env <- Sys.getenv()
  # An inherited project path can make package restoration change another project's library.
  inherited <- c("PYTHONPATH", "VIRTUAL_ENV", "UV_PROJECT", "UV_WORKING_DIR", "UV_PROJECT_ENVIRONMENT",
                 "RENV_PROJECT", "RENV_PROFILE", "RENV_PATHS_LIBRARY_ROOT", "RENV_PATHS_LIBRARY",
                 "RENV_PATHS_RENV", "RENV_PATHS_LOCKFILE", "RENV_PATHS_SANDBOX")
  env <- env[!toupper(names(env)) %in% inherited]
  setup <- setup_steps(plan)
  for (label in names(setup)) {
    command <- setup[[label]]
    if (command[1] == "Rscript") {
      if (!nzchar(Sys.getenv("CI")) && setequal(example_inputs(plan, config), names(plan$inputs))) {
        command <- c(command, "example")
      }
      renv <- file.path(folder, "renv")
      env["RENV_PATHS_RENV"] <- renv
      env["RENV_PATHS_LIBRARY"] <- file.path(renv, "library")
      env["RENV_PATHS_LOCKFILE"] <- file.path(folder, "renv.lock")
      env["RENV_PATHS_SANDBOX"] <- file.path(renv, "sandbox")
      env["RENV_CONFIG_CACHE_ENABLED"] <- "FALSE"
    }
    run_step(command, folder, env, label, config$personal_data)
    if (command[1] == "Rscript") {
      profile <- file.path(folder, ".reproduce.Rprofile")
      writeLines('renv::load(project = Sys.getenv("STUDY_ROOT"), quiet = TRUE)', profile)
      env["R_PROFILE_USER"] <- profile
      env["STUDY_ROOT"] <- folder
    } else {
      bin <- file.path(folder, ".venv", if (windows) "Scripts" else "bin")
      env["PATH"] <- paste(bin, env["PATH"], sep = .Platform$path.sep)
      env["VIRTUAL_ENV"] <- dirname(bin)
      env["QUARTO_PYTHON"] <- file.path(bin, if (windows) "python.exe" else "python")
    }
  }
  produced <- character()
  for (step in names(plan$steps)) {
    results <- Filter(\(result) result$step == step, plan$results)
    for (result in results) {
      if (!file.exists(project_path(result$path, folder))) next
      stop("Output ", result$path, " already exists before ", step, ".")
    }
    command <- unlist(plan$steps[[step]])
    if (command[1] %in% c("python", "python3") && "uv.lock" %in% plan$files) command[1] <- env["QUARTO_PYTHON"]
    run_step(command, folder, env, step, config$personal_data)
    issues <- character()
    for (key in names(results)) {
      result <- results[[key]]
      name <- result$path
      actual <- project_path(name, folder)
      if (!is_file(actual)) stop(step, ": missing output ", name)
      change <- difference(project_path(name), actual, result)
      if (nzchar(change)) {
        issues <- c(issues, paste0(step, ": ", key, " (", name, "): ", change))
      } else if (step != tail(names(plan$steps), 1)) {
        produced[name] <- checksum(actual)
      }
    }
    if (length(issues)) return(issues)
  }
  for (name in names(produced)) {
    path <- project_path(name, folder)
    if (!is_file(path) || checksum(path) != produced[[name]]) stop("A later step changed or removed ", name, ".")
  }
  issues <- manuscript(plan, folder)
  if (!length(issues)) {
    for (key in names(plan$results)) cat("Matched ", key, " (", plan$results[[key]]$path, ")\n", sep = "")
  }

  issues
}

archive_study <- function(plan, config, options) {
  files <- sort(union(review_files(plan, config), example_inputs(plan, config)))
  missing <- files[!vapply(files, \(name) is_file(project_path(name)), logical(1))]
  if (length(missing)) return(paste("Missing archive file:", missing))
  if (is.null(options$output)) {
    cat("Review these files before creating the archive with --output FILE.zip:", files, sep = "\n")
    if (isTRUE(options$anonymous)) return(identifying(files, options$hide))
    return(character())
  }
  target <- absolute(options$output, getwd())
  if (tolower(path_ext(target)) != "zip" || file.exists(target) || is_link(target) ||
      any_protected(target, root, file.path(root, config$raw))) {
    stop("Choose a new .zip file outside the raw data folder.")
  }
  pending <- tempfile(tmpdir = dirname(target), fileext = ".zip")
  on.exit(if (file.exists(pending)) file_delete(pending))
  zip::zip(pending, files, recurse = FALSE, root = root)
  # Unlike a move, this copy never replaces a file that appeared in the meantime.
  file_copy(pending, target)
  cat("Created ", target, ". Review permissions and contents before sharing.\n", sep = "")
  character()
}

workflow <- function(args) {
  action <- args[1]
  if (!action %in% c("preview", "doctor", "check", "reproduce", "archive")) {
    stop("Choose preview, doctor, check, reproduce or archive.")
  }
  if (identical(args[2], "--fingerprint")) {
    files <- args[-(1:2)]
    if (action != "check" || !length(files) || any(startsWith(files, "-"))) stop("Use check --fingerprint FILE.")
    for (name in files) cat(checksum(project_path(name)), name, "\n")
    return(invisible())
  }
  archiving <- action == "archive"
  options <- options_for(args[-1], if (archiving) c("output", "hide"), if (archiving) "anonymous", "hide")
  if (length(options$files) > as.integer(action == "preview")) stop("Only preview accepts a study folder.")
  if (length(options$hide) && !isTRUE(options$anonymous)) stop("--hide needs --anonymous.")
  if (isTRUE(options$anonymous) && length(options$output)) {
    stop("Review the anonymous report before creating the archive.")
  }
  if (action == "preview") {
    folder <- if (length(options$files)) normalizePath(options$files, winslash = "/", mustWork = TRUE) else root
    config <- load_config(folder)
    plan <- read_plan(config, folder)
    preview <- plan[intersect(c("files", "steps", "results", "hypotheses", "claims"), names(plan))]
    preview$files <- as.list(plan$files)
    preview$inputs <- as.list(names(plan$inputs))
    preview$setup <- as.list(names(setup_steps(plan)))
    cat(json_text(preview), "\n")
    return(invisible())
  }
  config <- load_config()
  if (action == "doctor") {
    issues <- doctor(config)
  } else if (action == "check" && !file.exists(project_path(plan_name))) {
    issues <- problems("all")
    cat("No study.json. Only project files checked.\n")
  } else {
    plan <- read_plan(config)
    issues <- verify(plan, config)
    if (!length(issues) && action == "reproduce") issues <- reproduce(plan, config)
    if (!length(issues) && action == "archive") issues <- archive_study(plan, config, options)
  }
  issues_found(issues, paste0(action, " completed."))
}
