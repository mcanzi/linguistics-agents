# linguistics-agents 0.4.0

* Hooks allow a new raw file to be imported with `mv -n` and checksums to be calculated with
  `workflow.py check --fingerprint`. Literal commit messages can mention raw paths and quoted
  Git heredocs can contain apostrophes.

* Added a guidance edition for researchers who want the methods guides without installing project tools.
* Setup now stops before adopting unrelated tools or changing the permissions of hard linked raw files.
  The session log uses an atomic replacement and respects read only files. Hooks check paths through
  symbolic links and stop a commit when table inspection fails.
* The privacy check now flags Excel files and other recognised binary tables for researcher review.
* Corrected the data dictionary, Git recovery steps, package and cache instructions, and guidance on
  mixed models, vowel normalisation and experiment timing.
* Local teaching examples now warn about a different R version and continue with the selected R.
  Research projects and CI still require the recorded version.
* Added automatic checks that rebuild the experiment and vowels archives with R, Quarto and Praat on GitHub Actions.
* Setup now stops before writing through symbolic links or changing permissions in a linked raw data folder.
* The workflow now checks study files outside the raw data folder even when Git ignores them.
* Renamed the ToBI example from `corpus` to `agreement`.
* Recommended Quarto as the default manuscript format for new projects. Researchers can also choose Word,
  LaTeX or Markdown. New READMEs explain how to check results in the chosen format.
* Moved the three examples into the standard project folders and added a reproducible figure to each.
  The simulated inputs are read only and stay outside Git. Example archives include the original CSVs.
* Compared each rebuilt result at its declared step and checked that later steps leave it intact.
* Checked registered hypotheses against result IDs and dated decisions. Added checks of linked manuscript
  passages against saved and rebuilt CSV tables.
* Compared the reaction time estimates with and without training trials and added agent review scenarios.
* Fixed cleanup of temporary renv libraries on Python 3.9 so it leaves linked package permissions intact.
* Pinned renv in both R examples and reused the installed copy when its version matches.
* Moved the software requirements into the skill instructions for compatibility with the Codex validator.
* Added `references.py`, which compares the title and year of each reference with the record of its DOI at doi.org.
* Added `workflow.py archive --anonymous`, which finds names, email addresses and paths that identify the authors
  before anonymous review.
* Noted a project without a Git remote in `workflow.py doctor`.
* Described projects without GitHub: Git on its own, other hosts and direct uploads to Zenodo.
* Added `workflow.py preview` to inspect a study from a trusted copy of the skill without running its code.
* Preserved Windows paths in shell checks and used forward slashes for data dictionary messages.
* Moved the Python 3.9 job to Ubuntu 24.04, limited test permissions and pinned the actions and CI tools.
* Added project diagnostics, input checksums, independent reruns and local archive review.
* Added three worked simling studies with reference outputs.
* Added workflows for research decisions, model outputs as data, multilingual and qualitative research,
  corpus analysis, annotation, power, preregistration and independent review.
* Checked staged data, documented columns and package pins. Project updates reuse hook settings.
* Reported malformed transcript entries and missing package locks in study plans.
* Preserved unrelated hooks during updates and rejected invalid settings before changing a project.
* Checked existing data when a staged dictionary changes. Streamed staged tables and retained only their headers for inspection.
* Protected existing log entries from blank purposes and invalid CSV records.
* Stopped project setup when Git reports a repository error, including a bare repository without a working tree.
