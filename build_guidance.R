# Build the guidance edition in a new directory, leaving both checkouts untouched.
library(fs)
library(jsonlite)

script <- sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE)[1])
root <- dirname(normalizePath(gsub("~+~", " ", script, fixed = TRUE), winslash = "/", mustWork = TRUE))
full <- file.path(root, "skills", "linguistics-agents")
source(file.path(full, "scripts", "common.R"))

omitted <- list(
  setup.md = NULL,
  project.md = "## AGENTS.md",
  transparency.md = "### Transcript folders",
  software_versions.md = c("### R packages with renv", "### Python packages with uv"),
  data_dictionary.md = "### Installing data-dict",
  forced_alignment.md = "## Installing the aligner"
)

omit_guide <- function(name) name %in% names(omitted) && is.null(omitted[[name]])

section <- function(path, heading) {
  lines <- read_lines(path)
  start <- which(lines == paste("##", heading))
  if (length(start) != 1L) stop(path, " needs exactly one heading ", heading)
  lines <- tail(lines, -start)
  end <- match(TRUE, startsWith(lines, "## "), length(lines) + 1L)
  trimws(paste(head(lines, end - 1L), collapse = "\n"))
}

shared <- function(path) {
  text <- read_text(path)
  tools <- "### With project tools"
  for (heading in c(tools, omitted[[basename(path)]])) {
    level <- if (heading == tools) 2L else nchar(sub(" .*", "", heading))
    pattern <- paste0("(?ms)^", literal_pattern(heading), "\\n.*?(?=^#{1,", level, "} |\\z)")
    if (heading != tools && sum(gregexpr(pattern, text, perl = TRUE)[[1]] > 0) != 1L) {
      stop(basename(path), " needs exactly one heading ", heading, " to leave out")
    }
    text <- gsub(pattern, "", text, perl = TRUE)
  }
  gsub(r"(<(https?://[^\s<>]+)>)", "[\\1](\\1)", trimws(text, "right"), perl = TRUE)
}

build <- function(destination, icon) {
  manifest <- ".claude-plugin/plugin.json"
  original <- read_json_file(file.path(root, manifest))
  plugin <- original[c("icon", "name", "version", "license", "author", "keywords")]
  plugin$name <- "linguistics-research"
  skill <- file.path("skills", plugin$name)
  plugin$repository <- paste0("https://github.com/mcanzi/", plugin$name)
  plugin$homepage <- plugin$repository
  plugin$description <- paste("Guide linguists through study design, data handling, annotation, phonetics, statistics,",
                              "reproducibility and manuscript review. Use for corpora, experiments, recordings, ratings,",
                              "transcripts, eye tracking, EEG, interviews, multilingual text and model outputs, and for",
                              "annotator agreement, mixed models, power, preregistration and replication.")
  plugin$privacyPolicyUrl <- paste0(plugin$repository, "#privacy-policy")
  if (tolower(path_ext(icon)) != path_ext(plugin$icon)) stop(icon, " must be a .png file like ", plugin$icon)
  if (!is_file(icon)) stop(icon, " does not exist")
  overview <- read_text(file.path(root, "guidance", "overview.md.in"))
  instructions <- read_text(file.path(root, "guidance", "instructions.md.in"))
  files <- list()
  files[[manifest]] <- json_text(plugin)
  files[["README.md"]] <- sub("{{editions}}", section(file.path(root, "README.md"), "Choosing an edition"),
                              overview, fixed = TRUE)
  files[[file.path(skill, "SKILL.md")]] <- c(
    "---", paste("name:", plugin$name), paste("description:", plugin$description), paste("license:", plugin$license),
    "metadata:", sprintf('  version: "%s"', plugin$version), paste("  repository:", plugin$repository), "---", "",
    sub("{{guides}}", section(file.path(full, "SKILL.md"), "Daily work"), instructions, fixed = TRUE)
  )
  for (guide in dir_ls(file.path(full, "references"), glob = "*.md")) {
    name <- basename(guide)
    if (omit_guide(name)) next
    files[[file.path(skill, "references", name)]] <- shared(guide)
  }
  if (!dir.create(destination, showWarnings = FALSE)) stop("Choose a new directory for ", destination)
  dir_create(file.path(destination, c(".claude-plugin", file.path(skill, "references"))))
  file_copy(file.path(root, "LICENSE"), destination)
  file_copy(icon, project_path(sub("^[.]/", "", plugin$icon), destination))
  for (name in names(files)) writeLines(enc2utf8(files[[name]]), file.path(destination, name), useBytes = TRUE)
}

if (sys.nframe() == 0L) {
  options <- options_for(commandArgs(TRUE), "icon")
  if (length(options$files) != 1L || !nonempty(options$icon)) stop("Supply DESTINATION --icon FILE.png")
  build(options$files, options$icon)
}
