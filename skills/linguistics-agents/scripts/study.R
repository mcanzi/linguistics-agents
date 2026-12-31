# Reads study.json and compares rebuilt results with the saved ones.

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
    if (!nonempty(step) || !strings(plan$steps[[step]])) {
      stop("Step ", step, " needs a command and its arguments as a list.")
    }
  }
  for (name in names(plan$inputs)) {
    info <- plan$inputs[[name]]
    if (!all(vapply(c("source", "version", "sha256"), \(key) nonempty(field(info, key)), logical(1)))) {
      stop(name, " needs a source, version or collection date, and sha256.")
    }
    project_path(name, folder)
  }
  tolerance <- \(x) is.numeric(x) && length(x) == 1L && is.finite(x) && x >= 0
  paths <- plan$files
  for (key in names(plan$results)) {
    result <- plan$results[[key]]
    if (!nonempty(key) || !field(result, "step") %in% names(plan$steps) || !nonempty(field(result, "path"))) {
      stop("Result ", key, " needs a file path and a step from study.json.")
    }
    if ("atol" %in% names(result)) {
      limit <- result$atol
      columns <- is_object(limit) && length(limit) > 0 && all(nzchar(trimws(names(limit)))) &&
        all(vapply(limit, tolerance, logical(1)))
      if (!endsWith(result$path, ".csv") || !(columns || tolerance(limit))) {
        stop(key, " needs a finite nonnegative CSV tolerance or a set of such tolerances by column.")
      }
    }
    paths <- c(paths, result$path)
  }
  for (name in paths) {
    if (inside(project_path(name, folder), file.path(folder, config$raw))) stop("Raw files belong only in inputs.")
  }
  if (anyDuplicated(path_key(c(paths, names(plan$inputs))))) stop("Give each file exactly one role in study.json.")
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

# NA marks a cell that holds other text, such as 5_0 or a number too large for R.
finite_number <- function(cells) {
  cells <- spaces(cells)
  numbers <- rep(NA_real_, length(cells))
  plain <- grepl(number_pattern, cells)
  numbers[plain] <- as.numeric(cells[plain])
  replace(numbers, !is.finite(numbers), NA)
}

# Distinct decimal strings can round to the same R number. Ignore only differences of notation.
decimal_key <- function(x) {
  x <- tolower(spaces(x))
  mantissa <- sub("e.*", "", x)
  exponent <- as.numeric(sub(".*e", "", ifelse(grepl("e", x), x, "0")))
  decimals <- nchar(sub("^[^.]*[.]?", "", mantissa))
  digits <- sub("^0+", "", gsub("[+.-]", "", mantissa))
  significant <- sub("0+$", "", digits)
  scale <- exponent - decimals + nchar(digits) - nchar(significant)
  ifelse(nzchar(significant), paste(startsWith(x, "-"), significant, scale), "0")
}

difference <- function(reference, actual, result) {
  if (file.size(actual) == 0) return("empty output")
  if (!"atol" %in% names(result)) return(if (checksum(actual) == checksum(reference)) "" else "different contents")
  old <- as.matrix(read_table(reference, header = FALSE))
  new <- as.matrix(read_table(actual, header = FALSE))
  if (!identical(dim(old), dim(new))) return("shape changed")
  changed <- which(old != new, arr.ind = TRUE)
  if (!nrow(changed)) return("")
  changed <- changed[order(changed[, 1], changed[, 2]), , drop = FALSE]
  left <- finite_number(old[changed])
  right <- finite_number(new[changed])
  gap <- abs(left - right)
  limit <- result[["atol"]]
  if (is_object(limit)) limit <- unlist(limit)[old[1, changed[, 2]]]
  # Allow subtraction roundoff at the boundary, capped relative to the requested tolerance.
  rounding <- pmin(.Machine$double.eps * pmax(abs(left), abs(right)), limit * 1e-10)
  within <- gap <= limit + rounding
  tied <- which(gap == 0)
  if (length(tied)) within[tied] <- decimal_key(old[changed][tied]) == decimal_key(new[changed][tied])
  equal <- changed[, 1] > 1 & !is.na(limit) & !is.na(gap) & within
  if (all(equal)) return("")
  first <- changed[which(!equal)[1], ]
  sprintf("row %d, column %d differs", first[1], first[2])
}
