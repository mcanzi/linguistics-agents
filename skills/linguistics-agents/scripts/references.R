# Compares each DOI in a bibliography with its record at doi.org. Only the DOIs are sent.

resolver_prefix <- "https?://(?:dx\\.)?doi\\.org/"

first_year <- function(text) {
  year <- regmatches(text, regexpr("\\d{4}", text))
  if (length(year)) year else ""
}

closing <- function(text, start, where) {
  open <- substr(text, start, start)
  close <- switch(open, "{" = "}", "(" = ")", '"')
  depth <- 0L
  size <- 4096L
  # A bibliography can hold thousands of entries, so only the next part of the text is read.
  for (from in seq(start + 1L, nchar(text) + 1L, by = size)) {
    chars <- strsplit(substr(text, from, from + size - 1L), "", fixed = TRUE)[[1]]
    for (i in which(chars %in% c("{", "}", close))) {
      if (depth == 0L && chars[i] == close) return(from + i - 1L)
      depth <- depth + (chars[i] == "{") - (chars[i] == "}")
    }
  }
  line <- length(strsplit(substr(text, 1, start), "\n", fixed = TRUE)[[1]])
  stop(where, ": a bracket or quote at line ", line, " is not closed.")
}

bib_fields <- function(rest, where) {
  fields <- list()
  while (grepl("[^,[:space:]]", rest)) {
    key <- regmatches(rest, regexec("^[\\s,]*([\\w:.+-]+)\\s*=\\s*", rest, perl = TRUE))[[1]]
    if (!length(key)) stop(where, ": cannot read the next field.")
    rest <- substring(rest, nchar(key[1]) + 1L)
    parts <- character()
    repeat {
      if (substr(rest, 1, 1) %in% c("{", '"')) {
        end <- closing(rest, 1L, where)
        parts <- c(parts, substr(rest, 2, end - 1L))
      } else {
        word <- regmatches(rest, regexpr("^[\\w:.+-]+", rest, perl = TRUE))
        if (!length(word)) stop(where, ": a field value is missing.")
        parts <- c(parts, word)
        end <- nchar(word)
      }
      rest <- substring(rest, end + 1L)
      if (!grepl("^\\s*#", rest)) break
      rest <- sub("^\\s*#\\s*", "", rest)
    }
    fields[[tolower(key[2])]] <- paste(parts, collapse = "")
  }
  fields
}

bibtex <- function(text, name) {
  entries <- list()
  offset <- 0L
  openings <- gregexpr("@\\s*\\w+\\s*[{(]", text)
  types <- gsub("[^[:alnum:]_]", "", regmatches(text, openings)[[1]])
  starts <- openings[[1]] + attr(openings[[1]], "match.length") - 1L
  for (i in seq_along(types)) {
    type <- types[i]
    start <- starts[i]
    # An @ inside an entry, as in an email address, opens no other one.
    if (start <= offset) next
    offset <- closing(text, start, name)
    if (tolower(type) %in% c("string", "comment", "preamble")) next
    body <- substr(text, start + 1L, offset - 1L)
    comma <- regexpr(",", body, fixed = TRUE)
    key <- trimws(substr(body, 1, comma - 1L))
    if (comma < 0L || !nzchar(key)) stop(name, ": an entry starts with its key and a comma.")
    fields <- bib_fields(substring(body, comma + 1L), paste(name, "entry", key))
    url <- trimws(field(fields, "url"))
    doi <- field(fields, "doi")
    if (!nzchar(doi) && grepl(paste0("^", resolver_prefix), url, ignore.case = TRUE, perl = TRUE)) doi <- url
    entries[[length(entries) + 1L]] <- list(key = key, doi = doi, title = field(fields, "title"),
                                          year = first_year(field(fields, "year", field(fields, "date"))))
  }
  entries
}

csl_year <- function(record) {
  issued <- record[["issued"]]
  if (!is_object(issued)) return("")
  parts <- issued[["date-parts"]]
  if (is_array(parts) && length(parts) && is_array(parts[[1]]) && length(parts[[1]])) {
    year <- parts[[1]][[1]]
    if ((is.integer(year) || is_text(year)) && grepl("^[0-9]+$", year)) return(as.character(year))
    return("")
  }
  first_year(field(issued, "raw", field(issued, "literal")))
}

csl_titles <- function(record) {
  text <- function(key) {
    value <- record[[key]]
    if (is_array(value)) return(paste(unlist(Filter(is_text, value)), collapse = " "))
    field(record, key)
  }
  title <- text("title")
  subtitle <- text("subtitle")
  c(title, if (nzchar(subtitle)) paste0(title, ": ", subtitle))
}

bibliography <- function(path) {
  kind <- tolower(path_ext(path))
  if (kind == "bib") return(bibtex(read_text(path), basename(path)))
  if (kind != "json") stop(path, " is not a .bib or CSL JSON file.")
  records <- read_json_file(path)
  if (!valid_list(records, is_object)) stop(path, " should hold a list of CSL JSON records.")
  lapply(seq_along(records), \(i) {
    item <- records[[i]]
    list(key = field(item, "id", paste("record", i)), doi = field(item, "DOI"),
         title = csl_titles(item)[1], year = csl_year(item))
  })
}

plain_title <- function(title) {
  # LaTeX commands for letters that Unicode does not split into a letter and an accent.
  letters <- c(ss = "ß", ae = "æ", AE = "Æ", oe = "œ", OE = "Œ", aa = "å", AA = "Å", o = "ø", O = "Ø",
               l = "ł", L = "Ł", i = "i", j = "j")
  text <- gsub(r"(\\(?:[`'^"~=.]|[uvHtcdbkr](?![A-Za-z])))", "", title, perl = TRUE)
  text <- replace_matches(text, "\\\\[A-Za-z]+\\*?", \(token) {
    name <- substring(token, 2)
    if (name %in% names(letters)) letters[[name]] else ""
  })
  if (grepl("&|<", text)) {
    document <- xml2::read_html(charToRaw(enc2utf8(paste0("<body>", text, "</body>"))),
                                options = c("NONET", "RECOVER", "NOERROR", "NOWARNING"))
    text <- xml2::xml_text(document)
  }
  stringi::stri_trans_nfkd(text) |> stringi::stri_trans_casefold() |> gsub("[^\\p{L}\\p{N}]", "", x = _, perl = TRUE)
}

lookup <- function(resolver, doi) {
  url <- paste0(resolver, gsub("%2F", "/", curl::curl_escape(doi), fixed = TRUE))
  limit <- 1024L * 1024L
  handle <- curl::new_handle(timeout = 20, protocols = 3L, redir_protocols = 3L, followlocation = TRUE,
                             maxfilesize = limit,
                             useragent = "linguistics-agents (https://github.com/mcanzi/linguistics-agents)")
  curl::handle_setheaders(handle, Accept = "application/vnd.citationstyles.csl+json")
  for (attempt in 1:2) {
    response <- tryCatch(curl::curl_fetch_memory(url, handle), error = identity)
    wait <- "1"
    if (inherits(response, "curl_error_filesize_exceeded")) return(list(unchecked = "the answer is larger than 1 MiB"))
    if (inherits(response, "error")) {
      reason <- paste0("doi.org could not be reached (", gsub("\\s+", " ", conditionMessage(response)), ")")
    } else {
      status <- response$status_code
      if (status == 404L) return(list(problem = "DOI not found"))
      if (status == 406L) return(list(unchecked = "its agency gives no CSL JSON. Check it by hand"))
      if (status == 204L) return(list(unchecked = "doi.org has no metadata for it. Check it by hand"))
      if (status == 200L) {
        bytes <- response$content
        if (length(bytes) > limit) return(list(unchecked = "the answer is larger than 1 MiB"))
        if (as.raw(0) %in% bytes || !validUTF8(rawToChar(bytes)) || !validate(rawToChar(bytes))) {
          return(list(unchecked = "the answer is not CSL JSON"))
        }
        record <- parse_json(rawToChar(bytes))
        if (!is_object(record)) return(list(unchecked = "the answer is not a CSL JSON record"))
        return(list(record = record))
      }
      reason <- paste("doi.org answered with status", status)
      if (status != 429L && status < 500L) return(list(unchecked = reason))
      wait <- field(curl::parse_headers_list(response$headers), "retry-after", "1")
    }
    if (attempt == 1) Sys.sleep(if (grepl("^\\d+$", wait)) min(as.numeric(wait), 30) else 1)
  }
  list(unchecked = paste0(reason, ", twice"))
}

references <- function(args) {
  options <- options_for(args, "resolver")
  resolver <- paste0(sub("/+$", "", field(options, "resolver", "https://doi.org/")), "/")
  if (!grepl("^https?://", resolver)) stop("Use an HTTP or HTTPS resolver.")
  files <- options$files
  if (!length(files)) {
    paper <- project_path("paper")
    files <- file.path("paper", list.files(paper, pattern = "[.]bib$"))
    files <- vapply(files, project_path, character(1))
  }
  if (!length(files)) stop("No .bib file in paper/. Name the bibliography to check.")
  items <- unlist(lapply(files, bibliography), recursive = FALSE)
  if (!length(items)) return(cat("No references in ", paste(files, collapse = ", "), ".\n", sep = ""))
  answers <- list()
  problems <- unchecked <- missing <- character()
  for (item in items) {
    if (!nzchar(trimws(item$doi))) {
      missing <- c(missing, item$key)
      next
    }
    doi <- gsub("[{}]", "", gsub("\\\\([_%&#])", "\\1", trimws(item$doi)))
    doi <- sub("^doi:\\s*", "", doi, ignore.case = TRUE)
    suffix <- sub(paste0("^", resolver_prefix), "", doi, ignore.case = TRUE, perl = TRUE)
    if (suffix != doi) doi <- curl::curl_unescape(sub("[?#].*$", "", suffix))
    if (!grepl("^10\\.\\d{4,9}/\\S+$", doi, perl = TRUE)) {
      problems <- c(problems, sprintf('%s: "%s" is not a DOI', item$key, item$doi))
      next
    }
    key <- tolower(doi)
    if (!key %in% names(answers)) answers[[key]] <- lookup(resolver, doi)
    result <- answers[[key]]
    label <- paste0(item$key, " (", doi, "): ")
    if (!is.null(result$problem)) {
      problems <- c(problems, paste0(label, result$problem))
    } else if (!is.null(result$unchecked)) {
      unchecked <- c(unchecked, paste0(label, result$unchecked))
    } else {
      titles <- csl_titles(result$record)
      year <- csl_year(result$record)
      if (!nonempty(item$title)) {
        problems <- c(problems, paste0(label, "the entry has no title"))
      } else if (!plain_title(item$title) %in% vapply(titles[nzchar(titles)], plain_title, character(1))) {
        problems <- c(problems, sprintf('%sthe title differs. Entry: "%s". DOI record: "%s"', label, item$title,
                                        titles[1]))
      }
      if (nzchar(year) && nzchar(item$year) && year != item$year) {
        problems <- c(problems, sprintf("%sthe year differs. Entry: %s. DOI record: %s", label, item$year, year))
      }
    }
  }
  groups <- list(Problems = problems, "Could not check" = unchecked,
                 "Without a DOI, to check against the publisher's page" = missing)
  for (name in names(groups)) {
    if (length(groups[[name]])) cat(paste0(name, ":"), paste0("- ", groups[[name]]), sep = "\n")
  }
  cat("References: ", length(items), ". DOIs asked: ", length(answers), ".\n", sep = "")
  if (length(problems) || length(unchecked)) quit(status = 1L)
  cat("Every DOI matches its record.\n")
}
