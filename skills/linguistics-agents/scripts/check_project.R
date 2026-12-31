# Checks files before a commit for raw data, personal data, size, data dictionary entries and pinned packages.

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
  wildcard <- function(name) gsub("*", "\\E.*\\Q", gsub("?", "\\E.\\Q", literal_pattern(name), fixed = TRUE), fixed = TRUE)
  reviewed <- paste0("^(?:", paste(vapply(config$reviewed, wildcard, character(1)), collapse = "|"), ")$")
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
    headers <- if (kind %in% delimited) table_headers(path)
    if (!grepl(reviewed, name, perl = TRUE)) {
      normalized <- gsub("^_|_$", "", gsub("[^a-z0-9]+", "_", tolower(unlist(headers))))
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
      issues <- c(issues, compare_columns(name, headers[[1]], dictionary))
    }
  }
  project <- everything[!inside(everything, config$raw)]
  c(issues, dependencies(folder, project), log_problems(folder), validate_dictionary(folder))
}

staged_objects <- function(names, option, ...) {
  request <- tempfile()
  on.exit(if (file.exists(request)) file_delete(request))
  writeBin(charToRaw(paste0(":", names, "\n", collapse = "")), request)
  git(c("cat-file", option), stdin = request, ...)
}

index_blobs <- function(names, snapshot) {
  if (!length(names)) return(invisible())
  response <- tempfile()
  on.exit(if (file.exists(response)) file_delete(response))
  staged_objects(names, "--batch", stdout = response)
  stream <- file(response, "rb")
  on.exit(close(stream), add = TRUE, after = FALSE)
  for (name in names) {
    header <- readLines(stream, n = 1L, warn = FALSE)
    if (!length(header) || !grepl("^[0-9a-f]+ blob [0-9]+$", header)) stop("Cannot read staged file ", name)
    size <- as.numeric(sub(".* ", "", header))
    target <- project_path(name, snapshot)
    dir_create(dirname(target))
    # The checks of a table need only its header, and a data file can be large.
    header_only <- name != log_name && tolower(path_ext(name)) %in% delimited
    keep <- if (header_only) min(size, 4L * (header_limit + 1L)) else size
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
  diff <- c("diff", "--name-only", "--diff-filter=ACDMRT")
  changed <- git_entries(c(diff, "--cached"))
  if (scope == "commit_all") changed <- union(changed, git_entries(diff))
  entries <- git_entries(c("ls-files", "--stage"))
  tracked <- sub("^[^\t]*\t", "", entries)
  if (any(grepl("[\r\n]", tracked))) stop("Rename files containing line breaks before committing.")
  links <- startsWith(entries, "120000 ")
  if (any(links & tracked %in% changed)) stop("Review staged symbolic links before committing.")
  # A submodule is a commit of another repository, which has no file here to check.
  tracked <- tracked[!startsWith(entries, "160000 ")]
  if (scope == "commit_all") tracked <- tracked[vapply(tracked, \(x) is_file(project_path(x)), logical(1))]
  kinds <- tolower(path_ext(tracked))
  if (dictionary_name %in% changed) {
    changed <- union(changed, tracked[startsWith(tracked, "data/") & kinds %in% data_formats])
  }
  files <- sort(intersect(changed, tracked))
  if (scope == "commit_all") return(inspect_files(root, config, tracked, files))
  # The commit holds the staged version of a file, which can differ from the one in the folder.
  snapshot <- dir_create(tempfile())
  on.exit(dir_delete(snapshot))
  sizes <- numeric()
  if (length(files)) {
    result <- staged_objects(files, "--batch-check=%(objectsize)")
    lines <- strsplit(result$stdout, "\n", fixed = TRUE)[[1]]
    if (length(lines) != length(files) || !all(grepl("^[0-9]+$", lines))) stop("Cannot read staged file sizes.")
    sizes <- setNames(as.numeric(lines), files)
  }
  needed <- tracked %in% c(config_name, dictionary_name, log_name, lock_files) | kinds %in% documents |
    (tracked %in% files & kinds %in% delimited)
  index_blobs(tracked[needed & !inside(tracked, config$raw)], snapshot)
  if (config_name %in% tracked) config <- load_config(snapshot)
  unique(c(inspect_files(snapshot, config, tracked, files, sizes), log_problems(root)))
}

check_project <- function(args) {
  if (length(args) && !identical(args, "--all")) stop("Run check_project with no options or with --all.")
  issues_found(problems(if (length(args)) "all" else "staged"), "No problems found.")
}
