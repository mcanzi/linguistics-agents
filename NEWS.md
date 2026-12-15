# linguistics-agents 0.4.0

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
