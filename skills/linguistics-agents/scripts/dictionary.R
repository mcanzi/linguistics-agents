# Compares the header of each table with its entry in data/data-dict.yaml.

header_limit <- 65536L
delimited <- c("csv", "tsv")

table_headers <- function(path) {
  stream <- file(path, "rb")
  on.exit(close(stream))
  bytes <- readBin(stream, "raw", 4L * (header_limit + 1L))
  end <- match(TRUE, bytes %in% as.raw(c(10, 13)), length(bytes) + 1L)
  bytes <- head(bytes, end - 1L)
  problem <- paste0("Check the header of ", basename(path), ".")
  if (as.raw(0) %in% bytes) stop(problem)
  line <- rawToChar(bytes)
  long <- length(bytes) > 4L * header_limit
  if (!long && !validUTF8(line)) stop("Save ", basename(path), " as UTF-8. Its header has letters in another encoding.")
  line <- sub("^\ufeff", "", line)
  if (long || nchar(line) > header_limit) {
    stop(basename(path), " has a header longer than ", header_limit, " characters.")
  }
  if (!nzchar(trimws(line))) stop(problem)
  # Keep the usual delimiter for the dictionary. Check all plausible readings for personal columns.
  separators <- if (tolower(path_ext(path)) == "tsv") "\t" else if (grepl(";", line)) {
    if (grepl(",", line)) c(",", ";") else ";"
  } else ","
  headers <- list()
  for (sep in separators) {
    text <- paste0(line, sep)
    pattern <- paste0('\\G(?:"(?:[^"]++|"")*+"|[^"', sep, ']*+)', sep)
    matches <- regmatches(text, gregexpr(pattern, text, perl = TRUE))[[1]]
    if (paste(matches, collapse = "") != text) next
    fields <- substr(matches, 1L, nchar(matches) - 1L)
    headers[[sep]] <- gsub('""', '"', sub('^"(.*)"$', "\\1", fields), fixed = TRUE)
  }
  if (!length(headers)) stop(problem)
  headers
}

dictionary_tables <- function(folder) {
  path <- project_path(dictionary_name, folder)
  if (!is_file(path)) return(list())
  lines <- read_lines(path)
  clean <- function(text) gsub("^[\"']|[\"']$", "", trimws(sub(" #.*", "", text)))
  columns <- list()
  aliases <- character()
  level <- Inf
  for (line in lines) {
    entry <- regmatches(line, regexec("^( *)-\\s+name:\\s*(.+)", line))[[1]]
    if (length(entry)) {
      depth <- nchar(entry[2])
      name <- clean(entry[3])
      if (depth <= level) {
        level <- depth
        key <- name
        columns[[key]] <- character()
      } else {
        columns[[key]] <- c(columns[[key]], name)
      }
    } else if (length(columns)) {
      source <- regmatches(line, regexec("^\\s+(parquet|csv|tsv|path|source):\\s+([^#]+)", line))[[1]]
      if (length(source)) aliases[sub("^\\./", "", clean(source[3]))] <- key
    }
  }
  for (name in names(aliases)) columns[[name]] <- columns[[aliases[[name]]]]
  columns
}

compare_columns <- function(name, fields, dictionary) {
  relative <- sub("^data/", "", name)
  keys <- c(name, relative, if (!grepl("/", relative)) path_ext_remove(relative))
  match <- intersect(keys, names(dictionary))
  if (!length(match)) return(paste(name, "is not described in", dictionary_name))
  if (is.null(fields)) return(character())
  columns <- dictionary[[match[1]]]
  issues <- character()
  if (!length(fields) || any(!nzchar(trimws(fields))) || anyDuplicated(fields)) {
    issues <- paste(name, "needs a nonempty header with unique column names.")
  }
  differences <- list(missing = setdiff(fields, columns), extra = setdiff(columns, fields))
  for (label in names(differences)) {
    values <- differences[[label]]
    if (length(values)) issues <- c(issues, paste0(name, " columns in ", dictionary_name, ", ", label, ": ",
                                                 paste(sort(values), collapse = ", ")))
  }

  issues
}

validate_dictionary <- function(folder) {
  program <- Sys.which("data-dict")
  if (!nzchar(program) || !is_file(file.path(folder, dictionary_name))) return(character())
  result <- processx::run(program, c("validate-spec", dictionary_name), wd = folder, timeout = 60,
                          error_on_status = FALSE)
  if (result$timeout) return("data-dict validate-spec took longer than a minute. Run it by hand.")
  if (!result$status) return(character())
  lines <- strsplit(paste0(result$stdout, result$stderr), "\n", fixed = TRUE)[[1]]
  c(paste(dictionary_name, "does not follow the data-dict format."), head(lines, 20))
}
