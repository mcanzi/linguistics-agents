# Searches a study for names, email addresses and folders that could identify the authors.

citation_authors <- function(path) {
  lines <- read_lines(path)
  value <- r"--((?:"([^"]*)"|'((?:[^']|'')*)'|([^"'\s].*?))\s*(?:\s#.*)?$)--"
  entry <- paste0("^\\s*(?:-\\s+)?(given-names|family-names|name|alias|email|orcid|affiliation):\\s*", value)
  authors <- character()
  listed <- FALSE
  given <- family <- ""
  for (line in c(lines, "end:")) {
    new_item <- grepl("^\\s*-\\s", line)
    heading <- grepl("^[^ #-]", line)
    if (listed && (new_item || heading)) {
      authors <- c(authors, paste(given, family), family)
      given <- family <- ""
    }
    if (heading) listed <- startsWith(line, "authors:")
    if (!listed) next
    item <- regmatches(line, regexec(entry, line, perl = TRUE))[[1]]
    if (!length(item)) next
    text <- gsub("''", "'", paste(item[3:5], collapse = ""), fixed = TRUE)
    if (item[2] == "given-names") {
      given <- text
    } else if (item[2] == "family-names") {
      family <- text
    } else {
      authors <- c(authors, sub("^https?://orcid[.]org/", "", text))
    }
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
      address <- regmatches(url, regexec("(?:://|@)[^/:]+(?::\\d+(?=/))?[/:](.*)/[^/]+$", url, perl = TRUE))[[1]]
      # GitLab groups can hold other groups. The first names the owner and the last one the repository's folder.
      groups <- strsplit(address[2], "/", fixed = TRUE)[[1]]
      if (length(address)) terms <- c(terms, groups[c(1L, length(groups))])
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
  # Macs store ü in some file names as u and a separate accent.
  terms <- trimws(stringi::stri_trans_nfc(terms))
  terms <- terms[nchar(terms) > 1 & !duplicated(tolower(terms))]
  if (!length(terms)) return("Nothing was searched. Supply names with --hide.")
  cat("Searched file names and text for", length(terms), "terms from", paste(unique(sources), collapse = ", "), "\n")
  terms <- terms[order(nchar(terms), decreasing = TRUE)]
  pattern <- paste0("(?<![[:alnum:]])(", paste(literal_pattern(terms), collapse = "|"), ")(?![[:alnum:]])")
  hits <- function(text) {
    text <- stringi::stri_trans_nfc(text)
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
