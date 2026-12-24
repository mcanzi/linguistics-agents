# Finds the languages used in a project and checks that their packages have fixed versions.

lock_files <- c("renv.lock", "uv.lock", "requirements.txt", "poetry.lock", "environment.yml")
documents <- c("qmd", "rmd", "ipynb")

languages <- function(folder, files) {
  files <- files[!grepl("^(tools|renv|[.]venv)/", files)]
  kinds <- tolower(path_ext(files))
  used <- c(if ("r" %in% kinds) "r", if ("py" %in% kinds) "python")
  for (name in files[kinds %in% documents]) {
    path <- file.path(folder, name)
    if (tolower(path_ext(name)) == "ipynb") {
      notebook <- read_json_file(path)
      metadata <- notebook[["metadata"]]
      if (!is_object(notebook) || (!is.null(metadata) && !is_object(metadata))) {
        stop("Check the notebook metadata in ", name)
      }
      language <- field(metadata[["language_info"]], "name", field(metadata[["kernelspec"]], "language", "python"))
      used <- c(used, tolower(language))
    } else {
      lines <- tolower(read_lines(path))
      chunks <- "^\\s*(`{3,}|~{3,})\\s*\\{\\s*(python|r)\\b.*"
      used <- c(used, sub(chunks, "\\2", grep(chunks, lines, value = TRUE)))
    }
  }
  unique(used)
}

pinned <- function(folder, name) {
  path <- project_path(name, folder)
  if (!is_file(path)) return(FALSE)
  text <- read_text(path)
  if (name == "renv.lock") {
    if (!validate(text)) return(FALSE)
    lock <- parse_json(text)
    return(is_object(lock) && nonempty(field(lock[["R"]], "Version")) && is_object(lock[["Packages"]]) &&
           all(vapply(lock$Packages, \(x) nonempty(field(x, "Version")), logical(1))))
  }
  if (name %in% c("uv.lock", "poetry.lock")) {
    packages <- strsplit(text, "(?m)^\\[\\[package\\]\\]", perl = TRUE)[[1]][-1]
    return(length(packages) > 0 && all(grepl('(?m)^version\\s*=\\s*"[^"]+"', packages, perl = TRUE)))
  }
  lines <- trimws(sub("#.*", "", strsplit(text, "\n", fixed = TRUE)[[1]]))
  if (name == "environment.yml") {
    start <- match("dependencies:", lines)
    if (is.na(start)) return(FALSE)
    entries <- grep("^-\\s+", tail(lines, -start), value = TRUE)
    return(length(entries) > 0 && all(grepl("^-\\s+[\\w.-]+={1,2}[\\w.+!-]+(=[\\w.-]+)?$", entries, perl = TRUE)))
  }
  entries <- lines[nzchar(lines)]
  length(entries) > 0 && all(grepl(r"(^[\w.\[\],-]+\s*==\s*[\w.+!-]+(?:\s*;.+)?$)", entries, perl = TRUE))
}

dependencies <- function(folder, files, study = FALSE) {
  used <- languages(folder, files)
  issues <- character()
  if ("r" %in% used && ((study && !"renv.lock" %in% files) || !pinned(folder, "renv.lock"))) {
    issues <- "R code but no renv.lock with versions. Run renv::snapshot() and include the lock file."
  }
  if (!"python" %in% used) return(issues)
  if (study) {
    if (!all(c("uv.lock", "pyproject.toml") %in% files) || !pinned(folder, "uv.lock")) {
      issues <- c(issues, "Include pyproject.toml and a pinned uv.lock in files.")
    }
  } else if (!any(vapply(lock_files[-1], \(x) pinned(folder, x), logical(1)))) {
    issues <- c(issues, "Python code needs pinned versions. Create uv.lock or pin each requirement with ==.")
  }

  issues
}
