citation_authors <- function(path) {
  lines <- read_lines(path)
  authors <- character()
  listed <- FALSE
  given <- family <- ""
  for (line in c(lines, "end:")) {
    new_item <- grepl("^\\s*-\\s", line)
    heading <- grepl("^[^ -]", line)
    if (listed && (new_item || heading)) {
      authors <- c(authors, paste(given, family), family)
      given <- family <- ""
    }
    if (heading) listed <- startsWith(line, "authors:")
    if (!listed) next
    item <- regmatches(line, regexec(r"(^\s*(?:-\s+)?(given-names|family-names|name):\s*["']?([^"'#]*?)["']?\s*$)",
                                   line, perl = TRUE))[[1]]
    if (!length(item)) next
    if (item[2] == "given-names") given <- item[3]
    if (item[2] == "family-names") family <- item[3]
    if (item[2] == "name") authors <- c(authors, item[3])
  }
  trimws(authors)
}

identifying <- function(files, hide) {
  home <- path.expand("~")
  terms <- c(home, chartr("\\", "/", home), chartr("/", "\\", home), hide)
  sources <- c("the home folder", if (length(hide)) "--hide")
  if (file.exists(file.path(root, ".git"))) {
    for (variable in c("GIT_AUTHOR_IDENT", "GIT_COMMITTER_IDENT")) {
      result <- git(c("var", variable), check = FALSE)
      if (result$status != 0L) {
        cat(variable, " not searched: ", tail(strsplit(trimws(result$stderr), "\n")[[1]], 1), "\n", sep = "")
        next
      }
      id <- regmatches(result$stdout, regexec("^(.*?) <(.*?)>", result$stdout, perl = TRUE))[[1]]
      if (length(id)) {
        terms <- c(terms, id[2], sub("^.*\\s", "", id[2]), id[3])
        sources <- c(sources, "the Git name and email")
      }
    }
    remotes <- strsplit(git(c("remote", "-v"))$stdout, "\n", fixed = TRUE)[[1]]
    for (line in remotes) {
      url <- strsplit(line, "\\s+")[[1]][2]
      owner <- regmatches(url, regexec("(?:://|@)[^/:]+[/:](?:.*/)?([^/]+)/[^/]+$", url, perl = TRUE))[[1]]
      if (length(owner)) terms <- c(terms, owner[2])
    }
    sources <- c(sources, "the Git remotes")
  } else {
    cat("No Git repository here, so the Git name, email and remotes were not searched.\n")
  }
  citation <- project_path("CITATION.cff")
  if (is_file(citation)) {
    terms <- c(terms, citation_authors(citation))
    sources <- c(sources, "CITATION.cff")
  }
  terms <- trimws(terms)
  terms <- terms[nchar(terms) > 1 & !duplicated(tolower(terms))]
  if (!length(terms)) return("Nothing was searched. Supply names with --hide.")
  cat("Searched file names and text for", length(terms), "terms from", paste(unique(sources), collapse = ", "), "\n")
  terms <- terms[order(nchar(terms), decreasing = TRUE)]
  pattern <- paste0("(?<![[:alnum:]])(", paste(literal_pattern(terms), collapse = "|"), ")(?![[:alnum:]])")
  hits <- function(text) {
    found <- regmatches(text, gregexpr(pattern, text, perl = TRUE, ignore.case = TRUE))
    lapply(found, \(matches) terms[unique(match(tolower(matches), tolower(terms)))])
  }
  issues <- unread <- character()
  for (name in files) {
    for (term in hits(name)[[1]]) issues <- c(issues, sprintf('%s: the file name has "%s"', name, term))
    path <- project_path(name)
    bytes <- read_bytes(path)
    if (as.raw(0) %in% bytes || !validUTF8(rawToChar(bytes))) {
      unread <- c(unread, name)
      next
    }
    lines <- strsplit(rawToChar(bytes), "\r\n|\r|\n")[[1]]
    found <- hits(lines)
    for (line in which(lengths(found) > 0)) {
      issues <- c(issues, sprintf('%s:%d: "%s"', name, line, found[[line]]))
    }
  }
  if (length(unread)) {
    cat("Not text, so not searched. Check their contents and document properties by hand:", unread, sep = "\n")
  }

  issues
}
