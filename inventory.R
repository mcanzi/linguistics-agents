# Check the source files and compare the guidance edition with a fresh build.
entry <- sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE)[1])
source(file.path(dirname(gsub("~+~", " ", entry, fixed = TRUE)), "build_guidance.R"))

prose <- function(text) {
  gsub(r"((?ms)^ {0,3}(`{3,}|~{3,})[^\n]*\n.*?(?:^ {0,3}\1[ \t]*$|\z))", "", text, perl = TRUE)
}

links <- function(text) {
  pattern <- r"((?<=\]\()[^ )]+(?=\)))"
  text <- prose(text)
  found <- regmatches(text, gregexpr(pattern, text, perl = TRUE))[[1]]
  found[!grepl("^(https?://|mailto:)", found)]
}

anchors <- function(text) {
  headings <- regmatches(text, gregexpr("(?m)^#{1,6} .+$", text, perl = TRUE))[[1]]
  labels <- trimws(tolower(sub("^#+ ", "", headings)))
  slugs <- gsub(" ", "-", gsub("(*UCP)[^\\w -]", "", labels, perl = TRUE), fixed = TRUE)
  make.unique(slugs, sep = "-")
}

documentation <- function(path, edition) {
  text <- read_text(path)
  targets <- links(text)
  problems <- character()
  for (link in targets) {
    name <- URLdecode(sub("#.*", "", link))
    anchor <- if (grepl("#", link, fixed = TRUE)) URLdecode(sub("^[^#]*#", "", link)) else ""
    target <- if (nzchar(name)) absolute(name, dirname(path)) else path
    if (!file.exists(target) || !inside(path_real(target), edition, ignore_case = windows)) {
      problems <- c(problems, paste(path, "links outside the edition or to a missing file:", target))
    } else if (nzchar(anchor) && (!is_file(target) || !anchor %in% anchors(prose(read_text(target))))) {
      problems <- c(problems, paste(path, "links to missing section", paste0(target, "#", anchor)))
    }
  }
  if (basename(path) == "SKILL.md") {
    guides <- paste0("references/", list.files(file.path(dirname(path), "references"), "[.]md$"))
    listed <- sub("#.*", "", links(section(path, "Daily work")))
    for (guide in setdiff(guides, listed)) {
      name <- basename(guide)
      if (edition == root && omit_guide(name) && guide %in% targets) next
      problems <- c(problems, paste(path, "is missing a guide in Daily work:", name))
    }
  }

  problems
}

guidance_issues <- function(guidance) {
  built <- tempfile()
  build(built, file.path(root, ".claude-plugin", "icon.png"))
  on.exit(dir_delete(built))
  edition <- path_real(if (is.null(guidance)) built else guidance)
  contents <- function(folder) {
    files <- dir_ls(folder, all = TRUE, recurse = TRUE, type = "file")
    paths <- as.character(path_rel(files, folder))
    paths[!grepl("(^|/)[.]git/|(^|/)[.]DS_Store$", paths)]
  }
  expected <- contents(built)
  actual <- contents(edition)
  extra <- c(setdiff(expected, actual), setdiff(actual, expected))
  problems <- if (length(extra)) paste("Unexpected or missing guidance file:", extra) else character()
  for (name in intersect(expected, actual)) {
    path <- file.path(edition, name)
    if (path_ext(name) == "md") problems <- c(problems, documentation(path, edition))
    if (!is.null(guidance) && path_ext(name) != "png" && !identical(read_bytes(path), read_bytes(file.path(built, name)))) {
      problems <- c(problems, paste("Guidance file differs from the shared source:", name))
    }
  }
  problems
}

inventory <- function(guidance) {
  issues <- guidance_issues(guidance)
  blocks <- new.env(parent = emptyenv())
  for (name in sort(unique(git_entries(c("ls-files", "-co", "--exclude-standard"))))) {
    ext <- path_ext(name)
    if (!ext %in% c("md", "R", "qmd", "praat", "py", "js")) next
    path <- project_path(name)
    if (!is_file(path)) next
    if (ext %in% c("md", "qmd")) issues <- c(issues, documentation(path, root))
    if (ext == "md" || startsWith(name, "tests/")) next
    if (ext == "py" && name != "skills/linguistics-agents/assets/hooks/linguistics-agents/__init__.py") {
      issues <- c(issues, paste("Unexpected Python script:", name))
    }
    lines <- read_lines(path)
    active <- ext != "qmd"
    start <- 1L
    for (i in seq_along(lines)) {
      line <- lines[i]
      fence <- ext == "qmd" && startsWith(line, "```")
      if (fence) active <- startsWith(line, "```{")
      if (fence || !active || !nzchar(trimws(line))) start <- i + 1L
      if (i - start < 2L) next
      key <- paste(trimws(lines[(i - 2L):i]), collapse = "\n")
      location <- paste0(name, ":", i - 2L)
      previous <- blocks[[key]]
      if (is.null(previous)) blocks[[key]] <- location else issues <- c(issues, paste("Repeated code at", previous, "and", location))
    }
  }
  issues
}

options <- options_for(commandArgs(TRUE), "guidance", "check")
if (length(options$files)) stop("Use --check or --guidance FOLDER.")
issues <- tryCatch(inventory(options$guidance), error = conditionMessage)
if (isTRUE(options$check) || !length(issues)) issues_found(issues, "Code and documentation checks passed.")
cat(issues, sep = "\n")
