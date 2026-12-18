plan_name <- "study.json"

study_files <- function(plan) {
  unique(c("README.md", plan_name, decisions_name, dictionary_name, plan$files, names(plan$inputs),
           vapply(plan$results, \(x) x$path, character(1))))
}

checksum <- function(path) digest::digest(file = path, algo = "sha256", serialize = FALSE)

read_plan <- function(config, folder = root) {
  path <- project_path(plan_name, folder)
  plan <- tryCatch(read_json_file(path), error = \(error) stop("Fix study.json. ", conditionMessage(error)))
  strings <- function(x) length(x) > 0 && valid_list(x, nonempty)
  if (!is_object(plan) || !strings(plan[["files"]])) stop("study.json needs a list of source files under files.")
  plan$files <- unlist(plan$files)
  for (key in c("inputs", "steps", "results")) {
    if (!is_object(plan[[key]]) || !length(plan[[key]])) stop("study.json needs a nonempty object for ", key, ".")
  }
  for (step in names(plan$steps)) {
    if (!nonempty(step) || !strings(plan$steps[[step]])) stop("Step ", step, " needs a command and its arguments as a list.")
  }
  for (name in names(plan$inputs)) {
    info <- plan$inputs[[name]]
    if (!all(vapply(c("source", "version", "sha256"), \(key) nonempty(field(info, key)), logical(1)))) {
      stop(name, " needs a source, version or collection date, and sha256.")
    }
    project_path(name, folder)
  }
  paths <- plan$files
  for (key in names(plan$results)) {
    result <- plan$results[[key]]
    if (!nonempty(key) || !field(result, "step") %in% names(plan$steps) || !nonempty(field(result, "path"))) {
      stop("Result ", key, " needs a file path and a step from study.json.")
    }
    if ("atol" %in% names(result)) {
      limit <- result$atol
      if (!endsWith(result$path, ".csv") || !is.numeric(limit) || length(limit) != 1L || !is.finite(limit) || limit < 0) {
        stop(key, " needs a finite nonnegative absolute tolerance for a CSV.")
      }
    }
    paths <- c(paths, result$path)
  }
  for (name in paths) {
    if (inside(project_path(name, folder), file.path(folder, config$raw))) stop("Raw files belong only in inputs.")
  }
  if (anyDuplicated(tolower(c(paths, names(plan$inputs))))) stop("Give each file exactly one role in study.json.")
  if ("hypotheses" %in% names(plan)) {
    ids <- plan$hypotheses
    if (!strings(ids) || any(trimws(unlist(ids)) != unlist(ids)) || anyDuplicated(ids) || !register %in% plan$files) {
      stop("List unique hypothesis IDs in hypotheses and include ", register, " in files.")
    }
  }
  validate_claims(plan)
  plan
}

number_pattern <- "^[+-]?([0-9]+([.][0-9]*)?|[.][0-9]+)([eE][+-]?[0-9]+)?$"

difference <- function(reference, actual, result) {
  if (file.size(actual) == 0) return("empty output")
  if (!"atol" %in% names(result)) return(if (checksum(actual) == checksum(reference)) "" else "different contents")
  old <- as.matrix(read_table(reference, header = FALSE))
  new <- as.matrix(read_table(actual, header = FALSE))
  if (!identical(dim(old), dim(new))) return("shape changed")
  changed <- which(old != new, arr.ind = TRUE)
  if (!nrow(changed)) return("")
  changed <- changed[order(changed[, 1], changed[, 2]), , drop = FALSE]
  left <- trimws(old[changed])
  right <- trimws(new[changed])
  numeric <- changed[, 1] > 1 & grepl(number_pattern, left) & grepl(number_pattern, right)
  a <- as.numeric(left[numeric])
  b <- as.numeric(right[numeric])
  equal <- numeric
  equal[numeric] <- is.finite(a) & is.finite(b) & abs(a - b) <= result$atol
  if (all(equal)) return("")
  first <- changed[which(!equal)[1], ]
  sprintf("row %d, column %d differs", first[1], first[2])
}
