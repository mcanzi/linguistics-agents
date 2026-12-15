# linguistics-agents 0.4.0

Development version.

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
