personal <- c(
  "name", "first_name", "firstname", "last_name", "lastname", "surname", "family_name", "full_name",
  "participant_name", "speaker_name", "email", "e_mail", "email_address", "phone", "phone_number",
  "telephone", "mobile", "address", "street", "postcode", "zip", "zip_code", "ip", "ip_address",
  "prolific_id", "prolific_pid", "worker_id", "workerid", "mturk_id", "date_of_birth", "birth_date",
  "birthdate", "birthday", "dob"
)
recordings <- c(
  "wav", "mp3", "flac", "m4a", "aac", "ogg", "aif", "aiff", "mp4", "mov", "avi", "mkv", "webm"
)
binary_tables <- c(
  "parquet", "feather", "arrow", "rds", "rda", "rdata", "xlsx", "xls", "xlsm", "xlsb", "ods", "sav", "dta"
)

data_formats <- c(delimited, binary_tables)
megabyte <- 1024L * 1024L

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

log_problems <- function(folder) {
  rows <- read_log(folder)
  missing <- !nzchar(trimws(rows$purpose))
  if (!any(missing)) return(character())
  ids <- ifelse(nzchar(rows$session), rows$session, rows$date)
  paste0(log_name, " has sessions without a purpose (", paste(ids[missing], collapse = ", "),
         '). Run Rscript --vanilla tools/run.R ai_log purpose "..." --session ID. ',
         'For other sessions, write "not recorded".')
}

inspect_files <- function(folder, config, everything, files, sizes = numeric()) {
  raw <- file.path(folder, config$raw)
  dictionary <- dictionary_tables(folder)
  issues <- character()
  patterns <- vapply(config$reviewed, glob2rx, character(1))
  for (name in files) {
    path <- file.path(folder, name)
    if (inside(path, raw)) {
      issues <- c(issues, paste(name, "is raw data. Ask the researcher to unstage it and check .gitignore."))
      next
    }
    size <- (if (length(sizes)) sizes[[name]] else file.size(path)) / megabyte
    if (size > config$max_file_mb) {
      issues <- c(issues, sprintf("%s has %.1f MB, more than the %g MB allowed by %s.", name, size,
                                 config$max_file_mb, config_name))
    }
    kind <- tolower(path_ext(name))
    fields <- if (kind %in% delimited) table_header(path)
    if (!any(vapply(patterns, \(pattern) grepl(pattern, name), logical(1)))) {
      normalized <- gsub("^_|_$", "", gsub("[^a-z0-9]+", "_", tolower(fields)))
      identifiers <- sort(intersect(normalized, personal))
      reason <- if (kind %in% binary_tables) {
        "cannot be checked for personal data automatically"
      } else if (length(identifiers)) {
        paste0("has columns that may hold personal data (", paste(identifiers, collapse = ", "), ")")
      } else if (kind %in% recordings && config$personal_data) {
        "is a recording, and recordings of people are personal data"
      }
      if (length(reason)) {
        issues <- c(issues, paste0(name, " ", reason, ". Only the researcher can add it to \"reviewed\" in ",
                                   config_name, " after checking it."))
      }
    }
    if (kind %in% data_formats && startsWith(name, "data/")) {
      issues <- c(issues, compare_columns(name, fields, dictionary))
    }
  }
  project <- everything[!startsWith(everything, paste0(config$raw, "/"))]
  c(issues, dependencies(folder, project), log_problems(folder), validate_dictionary(folder))
}

index_blobs <- function(names, snapshot) {
  if (!length(names)) return(invisible())
  request <- tempfile()
  response <- tempfile()
  on.exit(file_delete(c(request, response)[file.exists(c(request, response))]))
  writeBin(charToRaw(paste0(":", names, "\n", collapse = "")), request)
  git(c("cat-file", "--batch"), stdin = request, stdout = response)
  stream <- file(response, "rb")
  on.exit(close(stream), add = TRUE, after = FALSE)
  for (name in names) {
    header <- readLines(stream, n = 1L, warn = FALSE)
    if (!length(header) || !grepl("^[0-9a-f]+ blob [0-9]+$", header)) stop("Cannot read staged file ", name)
    size <- as.numeric(sub(".* ", "", header))
    target <- project_path(name, snapshot)
    dir_create(dirname(target))
    keep <- if (name != log_name && tolower(path_ext(name)) %in% delimited) min(size, 4L * (header_limit + 1L)) else size
    data <- readBin(stream, "raw", n = keep)
    if (length(data) != keep) stop("Incomplete staged file ", name)
    writeBin(data, target)
    seek(stream, where = size - keep + 1, origin = "current")
  }
}

problems <- function(scope, declared = character()) {
  config <- load_config()
  if (scope == "all") {
    files <- sort(union(git_entries(c("ls-files", "-co", "--exclude-standard")), declared))
    files <- files[vapply(files, \(name) is_file(project_path(name)), logical(1))]
    return(c(raw_checks(config), inspect_files(root, config, files, files)))
  }
  diff <- c("diff", "--name-only", "--diff-filter=ACDMR")
  changed <- git_entries(c(diff, "--cached"))
  if (scope == "commit_all") changed <- union(changed, git_entries(diff))
  entries <- git_entries(c("ls-files", "--stage"))
  tracked <- sub("^[^\t]*\t", "", entries)
  if (any(grepl("[\r\n]", tracked))) stop("Rename files containing line breaks before committing.")
  if (any(startsWith(entries, "120000 ") & tracked %in% changed)) stop("Review staged symbolic links before committing.")
  if (scope == "commit_all") tracked <- tracked[vapply(tracked, \(x) is_file(project_path(x)), logical(1))]
  kinds <- tolower(path_ext(tracked))
  if (dictionary_name %in% changed) {
    changed <- union(changed, tracked[startsWith(tracked, "data/") & kinds %in% data_formats])
  }
  files <- sort(intersect(changed, tracked))
  if (scope == "commit_all") return(inspect_files(root, config, tracked, files))
  snapshot <- dir_create(tempfile())
  on.exit(dir_delete(snapshot))
  sizes <- numeric()
  if (length(files)) {
    request <- tempfile()
    on.exit(file_delete(request), add = TRUE)
    writeBin(charToRaw(paste0(":", files, "\n", collapse = "")), request)
    result <- git(c("cat-file", "--batch-check=%(objectsize)"), stdin = request)
    lines <- strsplit(result$stdout, "\n", fixed = TRUE)[[1]]
    if (length(lines) != length(files) || !all(grepl("^[0-9]+$", lines))) stop("Cannot read staged file sizes.")
    sizes <- setNames(as.numeric(lines), files)
  }
  needed <- tracked %in% c(config_name, dictionary_name, log_name, lock_files) | kinds %in% documents |
    (tracked %in% files & kinds %in% delimited)
  index_blobs(tracked[needed & !startsWith(tracked, paste0(config$raw, "/"))], snapshot)
  if (config_name %in% tracked) config <- load_config(snapshot)
  unique(c(inspect_files(snapshot, config, tracked, files, sizes), log_problems(root)))
}

check_project <- function(args) {
  if (length(args) && !identical(args, "--all")) stop("Run check_project with no options or with --all.")
  issues_found(problems(if (length(args)) "all" else "staged"), "No problems found.")
}
