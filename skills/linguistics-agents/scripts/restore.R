# Restores the packages in renv.lock inside the temporary copy made by workflow reproduce.

libraries <- .libPaths()
renv::load(project = getwd(), quiet = TRUE)
lock <- renv::lockfile_read()
current <- as.character(getRversion())
message("Running R ", current)
if (current != lock$R$Version) {
  mismatch <- paste0("renv.lock specifies R ", lock$R$Version, ". Running R ", current, ".")
  if (!identical(commandArgs(trailingOnly = TRUE), "example")) stop(mismatch)
  warning(mismatch, " Continuing the teaching example with the same package and result checks.", call. = FALSE)
}
if (length(lock$Packages)) {
  # Packages already installed on this computer are copied, which saves downloading them again.
  renv::hydrate(packages = names(lock$Packages), sources = libraries, prompt = FALSE, report = FALSE)
}
if (identical(lock$Packages$renv$Version, as.character(getNamespaceVersion("renv")))) {
  stopifnot(file.copy(find.package("renv", lib.loc = libraries), renv::paths$library(), recursive = TRUE))
}
renv::restore(prompt = FALSE, strict = TRUE)
for (pkg in lock$Packages) {
  if (packageVersion(pkg$Package) != pkg$Version) stop("Version mismatch for ", pkg$Package)
}
