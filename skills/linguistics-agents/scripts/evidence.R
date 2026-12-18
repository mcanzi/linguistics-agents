register <- "preregistration.csv"
value_pattern <- "\\{([^{}:]+)(?::(\\.[0-9]{1,2}f))?\\}"

validate_claims <- function(plan) {
  if (!"claims" %in% names(plan)) return(invisible())
  if (!is_object(plan$claims) || !length(plan$claims)) stop("Give each manuscript claim an ID in claims.")
  for (key in names(plan$claims)) {
    link <- plan$claims[[key]]
    if (!nonempty(key) || !is_object(link)) stop("Each claim needs an ID and a link to its results.")
    for (kind in c("paper", "result")) {
      target <- field(link, kind)
      endings <- if (kind == "paper") c("md", "txt") else "csv"
      if (!target %in% names(plan$results) || !tolower(path_ext(plan$results[[target]]$path)) %in% endings) {
        stop("Claim ", key, " needs a ", kind, " result ID for ", paste(endings, collapse = " or "), ".")
      }
    }
    if (!is_object(link$where) || !all(vapply(link$where, is_text, logical(1)))) {
      stop("Claim ", key, " needs column names and text values in where.")
    }
    text <- field(link, "text")
    context <- gsub(value_pattern, "", text, perl = TRUE)
    if (!nonempty(context) || identical(text, context) || grepl("[{}]", context)) {
      stop("Claim ", key, " needs context and a numeric field such as {estimate:.2f} in text.")
    }
  }

  invisible()
}

registration <- function(plan, decisions) {
  if (!register %in% plan$files) return(character())
  fields <- c("hypothesis_id", "registration", "registered_on", "prediction", "outcome", "analysis",
              "result_id", "deviation", "decision_date")
  rows <- read_table(project_path(register))
  if (anyDuplicated(names(rows)) || !all(fields %in% names(rows))) stop("Check the columns in ", register, ".")
  rows[] <- lapply(rows, trimws)
  seen <- rows$hypothesis_id
  issues <- if (!length(seen)) "preregistration.csv has no hypotheses."
  for (i in seq_len(nrow(rows))) {
    row <- rows[i, ]
    key <- seen[i]
    if (duplicated(seen)[i]) issues <- c(issues, paste("Repeated hypothesis ID in", register, key))
    changed <- tolower(row$deviation) != "none"
    required <- setdiff(fields, if (changed) "result_id" else "decision_date")
    for (column in required) {
      if (!nzchar(row[[column]])) issues <- c(issues, paste(register, "needs", column, "for hypothesis", key))
    }
    if (nzchar(row$result_id) && !row$result_id %in% names(plan$results)) {
      issues <- c(issues, paste(key, "refers to unknown result", row$result_id))
    }
    dates <- c(row$registered_on, if (changed) row$decision_date)
    parsed <- as.Date(dates, format = "%Y-%m-%d")
    if (anyNA(parsed) || any(format(parsed) != dates)) {
      issues <- c(issues, paste("Check the registration and decision dates for", key))
    } else if (changed && parsed[2] < parsed[1]) {
      issues <- c(issues, paste(key, "has a decision before registration."))
    }
    if (changed) {
      recorded <- grepl(row$decision_date, decisions, fixed = TRUE) & grepl(word_pattern(key), decisions, perl = TRUE)
      if (!any(recorded)) issues <- c(issues, paste("Record the date and hypothesis", key, "together in decisions.md."))
    } else if (nzchar(row$decision_date)) {
      issues <- c(issues, paste(key, "has a decision date but no deviation."))
    }
  }
  if ("hypotheses" %in% names(plan)) {
    expected <- unlist(plan$hypotheses)
    for (id in setdiff(expected, seen)) issues <- c(issues, paste("Missing hypothesis in", register, id))
    for (id in setdiff(seen, expected)) issues <- c(issues, paste("Unknown hypothesis in", register, id))
  }

  issues
}

spaces <- function(text) trimws(gsub("\\s+", " ", text, perl = TRUE))

passage <- function(link, rows, path) {
  if (anyDuplicated(names(rows))) stop("Repeated columns in ", path, ".")
  keep <- rep(TRUE, nrow(rows))
  for (i in seq_along(link$where)) {
    column <- match(names(link$where)[i], names(rows))
    if (is.na(column)) stop("Check the columns in ", path, ".")
    keep <- keep & rows[[column]] == link$where[[i]]
  }
  if (sum(keep) != 1L) stop("Expected one matching row in ", path, ".")
  number <- function(token) {
    parts <- regmatches(token, regexec(value_pattern, token, perl = TRUE))[[1]]
    value <- trimws(rows[[parts[2]]][keep])
    if (!is_text(value) || !grepl(number_pattern, value) || !is.finite(as.numeric(value))) {
      stop("Expected a finite number in ", path, ", column ", parts[2], ".")
    }
    if (nzchar(parts[3])) sprintf(paste0("%", parts[3]), as.numeric(value)) else value
  }
  replace_matches(link$text, value_pattern, number) |> spaces()
}

manuscript <- function(plan, folder) {
  issues <- character()
  papers <- tables <- list()
  for (key in names(plan$claims)) {
    link <- plan$claims[[key]]
    paper <- plan$results[[link$paper]]$path
    source <- plan$results[[link$result]]$path
    if (is.null(papers[[paper]])) papers[[paper]] <- read_text(project_path(paper, folder)) |> spaces()
    issue <- tryCatch({
      if (is.null(tables[[source]])) tables[[source]] <- read_table(project_path(source, folder))
      expected <- passage(link, tables[[source]], source)
      pattern <- paste0("(?<![\\w.+−-])(?<!\\d,)", literal_pattern(expected), "(?![\\w%]|[.,]\\d)")
      matches <- gregexpr(pattern, papers[[paper]], perl = TRUE)[[1]]
      if (length(matches) != 1 || matches[1] < 0) paste("Expected one matching passage in", paper, "from", source)
    }, error = \(error) conditionMessage(error))
    if (length(issue)) issues <- c(issues, paste0("Claim ", key, ": ", issue))
  }

  issues
}
