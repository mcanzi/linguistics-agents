# linguistics-agents 0.4.0

Development version.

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
