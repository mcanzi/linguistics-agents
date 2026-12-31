# The log of AI sessions in ai_usage.csv, written by the hooks and by ai_log add and ai_log purpose.

log_fields <- c("date", "tool", "tool_version", "model", "skill_version", "session", "purpose")
log_name <- "ai_usage.csv"

read_log <- function(folder = root) {
  path <- project_path(log_name, folder)
  if (!file.exists(path)) return(as.data.frame(setNames(rep(list(character()), length(log_fields)), log_fields)))
  rows <- read_table(path)
  missing <- setdiff(log_fields, names(rows))
  if (length(missing)) stop(log_name, " lacks the columns ", paste(missing, collapse = ", "))
  if (length(rows) != length(log_fields)) stop(log_name, " has extra or repeated columns.")
  rows[log_fields]
}

write_log <- function(rows) {
  path <- project_path(log_name)
  if (file.exists(path)) {
    mode <- file_info(path)$permissions
    if (!writable(mode)) stop(log_name, " is read-only. Check its permissions.")
  }
  quote_field <- function(values) {
    quoted <- grepl('[,"\r\n]', values)
    values[quoted] <- paste0('"', gsub('"', '""', values[quoted], fixed = TRUE), '"')
    values
  }
  lines <- do.call(paste, c(lapply(rows, quote_field), sep = ","))
  # A complete new file replaces the log in one move, so an interruption cannot leave half a log.
  pending <- tempfile(tmpdir = root)
  connection <- file(pending, "wx", encoding = "UTF-8")
  on.exit(if (file.exists(pending)) file_delete(pending))
  tryCatch(writeLines(c(paste(log_fields, collapse = ","), lines), connection), finally = close(connection))
  if (file.exists(path)) file_chmod(pending, mode)
  file_move(pending, path)
}

remove_lock <- function(lock) {
  if (is_link(lock) || !dir.exists(lock) || length(dir_ls(lock, all = TRUE))) {
    stop("Expected an empty lock folder. Check ", lock, ".")
  }
  dir_delete(lock)
}

session_rows <- function(rows, session, tool) {
  which(rows$session == session & (!nzchar(tool) | rows$tool == tool))
}

stale_lock <- function(lock) isTRUE(difftime(Sys.time(), file.mtime(lock), units = "secs") > 60)

recover_lock <- function(lock) {
  cleanup <- paste0(lock, ".cleanup")
  if (!dir.create(cleanup, showWarnings = FALSE)) return(invisible())
  on.exit(remove_lock(cleanup))
  if (stale_lock(lock)) remove_lock(lock)
}

record <- function(session, models, ..., only_new = FALSE, purpose_only = FALSE) {
  lock <- file.path(root, paste0(".", log_name, ".lock"))
  deadline <- Sys.time() + 5
  # Only one process can create the folder, so parallel sessions write one after another.
  while (!dir.create(lock, showWarnings = FALSE)) {
    # A program that was stopped leaves its lock behind. Writing the log takes less than a second.
    if (stale_lock(lock)) recover_lock(lock)
    if (Sys.time() >= deadline) {
      stop("Cannot lock ", log_name, ". Check permissions and active sessions before removing ", basename(lock), ".")
    }
    Sys.sleep(0.05)
  }
  on.exit(remove_lock(lock))
  rows <- read_log()
  fields <- list(...)
  matches <- if (nzchar(session)) session_rows(rows, session, field(fields, "tool")) else if (purpose_only) seq_len(nrow(rows))
  if (length(matches)) {
    if (only_new) return(invisible())
    if (length(unique(rows$tool[matches])) > 1 && nzchar(session)) {
      stop("Several tools share this session ID. Add --tool with the tool name from ", log_name, ".")
    }
    i <- tail(matches, 1)
  } else {
    if (purpose_only) stop("No session ", session, " in ", log_name, ". Check the session ID.")
    i <- nrow(rows) + 1L
    rows[i, ] <- ""
    rows$date[i] <- format(Sys.Date())
    rows$session[i] <- session
  }
  for (key in names(fields)) {
    if (nzchar(fields[[key]])) rows[[key]][i] <- fields[[key]]
  }
  if (!purpose_only) {
    previous <- strsplit(rows$model[i], "; ", fixed = TRUE)[[1]]
    rows$model[i] <- unique(c(previous, models[nzchar(models)])) |> paste(collapse = "; ")
  }
  write_log(rows)
  rows[i, ]
}

disclosure <- function(rows) {
  if (!nrow(rows)) return(cat(log_name, " has no sessions yet.\n", sep = ""))
  rows$tool[rows$tool == ""] <- "An unnamed tool"
  sets <- lapply(strsplit(rows$model, "; ", fixed = TRUE), \(models) sort(unique(models)))
  groups <- paste(match(rows$tool, rows$tool), match(rows$tool_version, rows$tool_version), match(sets, sets))
  for (key in unique(groups)) {
    group <- rows[groups == key, ]
    days <- sort(unique(group$date))
    span <- if (length(days) == 1) days else paste(length(days), "days between", min(days), "and", max(days))
    named <- trimws(paste(group$tool[1], group$tool_version[1]))
    if (nzchar(group$model[1])) named <- paste(named, "with", gsub("; ", " and ", group$model[1], fixed = TRUE))
    purposes <- setdiff(group$purpose, c("", "not recorded"))
    purpose <- if (length(purposes)) paste0(", for ", paste(purposes, collapse = "; ")) else ""
    cat(named, ", on ", span, purpose, ".\n", sep = "")
  }
}

log_command <- function(args) {
  action <- args[1]
  if (identical(args, "disclosure")) return(disclosure(read_log()))
  adding <- identical(action, "add")
  if (!adding && !identical(action, "purpose")) stop("Choose add, purpose or disclosure.")
  allowed <- if (adding) c("tool", "model", "purpose", "tool-version", "date") else c("session", "tool")
  values <- options_for(args[-1], allowed)
  if (adding && length(values$files)) stop("Check the options for ", action, ".")
  purpose <- if (adding) field(values, "purpose") else values$files
  if (!nonempty(purpose)) stop("Describe the session purpose in a few words.")
  if (adding) {
    if (!nonempty(values[["tool"]]) || !nonempty(values$model)) stop("Supply --tool and --model.")
    if (!is.null(values$date) && !valid_date(values$date)) stop("Write --date as YYYY-MM-DD.")
    record("", values$model, tool = values[["tool"]], purpose = purpose,
           tool_version = field(values, "tool-version"), date = field(values, "date"),
           skill_version = field(load_config(), "skill_version"))
  } else {
    if ((!is.null(values$session) || !is.null(values$tool)) && !nonempty(values$session)) stop("Supply a session ID.")
    if (!is.null(values$tool) && !nonempty(values$tool)) stop("Supply the tool name.")
    record(field(values, "session"), character(), tool = field(values, "tool"), purpose = purpose, purpose_only = TRUE)
  }
  invisible()
}

posit_version <- function() {
  path <- "~/.positron/extensions/extensions.json"
  if (!file.exists(path)) return("")
  text <- read_text(path)
  installed <- if (validate(text)) parse_json(text) else FALSE
  if (!is.list(installed) || is_object(installed)) {
    message("Expected a list in extensions.json. Verify the Posit Assistant version.")
    return("")
  }
  for (item in installed) {
    if (is_object(item) && field(item[["identifier"]], "id") == "posit.assistant") return(field(item, "version"))
  }
  ""
}

session_details <- function(harness, event, session) {
  path <- field(event, "transcript_path")
  models <- field(event, "model")
  version <- ""
  paths <- character()
  if (harness == "posit-assistant") {
    if (grepl("^[[:alnum:]_.-]+$", session) && !session %in% c(".", "..")) {
      paths <- Sys.glob(file.path("~/.posit/assistant/workspaces/*", session, "lm-messages.jsonl")) |> head(1)
    }
    version <- posit_version()
  } else if (nzchar(path)) {
    if (is_file(path)) paths <- path
    if (harness == "claude-code") {
      folder <- file.path(path_ext_remove(path), "subagents")
      if (dir.exists(folder)) paths <- c(paths, dir_ls(folder, glob = "*.jsonl", type = "file"))
    }
  }
  for (path in paths) {
    stream <- file(path, "r", encoding = "UTF-8")
    index <- 0L
    tryCatch(repeat {
      line <- readLines(stream, n = 1, warn = FALSE)
      if (!length(line)) break
      index <- index + 1L
      if (!validate(line) || !is_object(entry <- parse_json(line))) {
        message("Invalid transcript entry at line ", index, ". Session details may be incomplete.")
        next
      }
      msg <- entry[["message"]]
      if (harness == "claude-code") {
        version <- field(entry, "version", version)
        model <- field(msg, "model")
        if (model != "<synthetic>") models <- union(models, model)
      } else if (harness == "codex") {
        payload <- entry[["payload"]]
        type <- field(entry, "type")
        if (type == "session_meta") version <- field(payload, "cli_version", version)
        if (type == "turn_context") models <- union(models, field(payload, "model"))
      } else if (field(msg, "role") == "assistant") {
        options <- msg[["providerOptions"]]
        if (is_object(options) && is_object(options[["providerMetadata"]])) {
          models <- union(models, vapply(options$providerMetadata, field, character(1), key = "modelId"))
        }
      }
    }, finally = close(stream))
  }
  list(version = version, models = models)
}
