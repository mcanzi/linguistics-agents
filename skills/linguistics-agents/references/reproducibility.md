# Reproducing an analysis

A reproduction checks reported numbers with the original data and analysis (Laurinavichyute et al.,
2022, p. 4). For new observations, see [replication](replication.md). This skill gives a
[reanalysis](analysis_choices.md#sensitivity-to-analysis-choices) with different choices its own result IDs.

Laurinavichyute et al. (2022, Results) reproduced the statistics in 20 of 59 papers (34%) published under
one journal’s open data policy. Among papers with accessible data, 19 of 32 with code and 1 of 19
without code met the strict criterion (Laurinavichyute et al., 2022, Table 1). The authors did not assess
whether each paper’s main claim held (Laurinavichyute et al., 2022, pp. 10–11).

- Record the steps from raw inputs to each result (Sandve et al., 2013, rule 1).
- Script data processing and document any manual actions (Wilson et al., 2017, 1e).
- Save intermediate results so that a mismatch can be traced to a step (Sandve et al., 2013, rule 5).
- Record random seeds (Sandve et al., 2013, rule 6).
- Save the data behind each figure (Sandve et al., 2013, rule 7).
- Link each claim to the result that supports it (Sandve et al., 2013, rule 9).

If someone sent you the study, [review it before running any code](#run-and-compare). See also the
[study plan](study_plan.md) and [software versions](software_versions.md).

## Run and compare

Inspect the commands, package sources and [error handling](code.md#error-handling) before running anything. Work on a
copy. Code in a temporary folder still runs with your permissions. For unfamiliar code use a separate environment
without signed-in accounts or access to personal files.

Even a successful run can produce different numbers ([Trisovic et al., 2022, RQ 10](code.md#sources)).
Compare intermediate outputs to locate differences (Sandve et al., 2013, rule 5). In this skill, report any mismatch.

In this skill, name only the estimate columns that allow a [tolerance](study_plan.md).
A single tolerance for the whole table can make numeric identifiers such as `001` and `1` match.
Record the unit and reason for each tolerance. For example, if only the estimate allows a difference of
0.01, 1.005 matches 1.000 and counts must still agree exactly.

### With project tools

1. From a trusted copy of the skill, run `Rscript --vanilla scripts/run.R workflow preview FOLDER` with the study
   folder. The preview reads the settings and plan without running the project's tools or opening the input data.
   Inspect the hooks as well before trusting the project. File names and command arguments can identify people. For
   confidential studies, the researcher previews and runs the workflow locally and reviews the report before sharing
   it.
2. Run `Rscript --vanilla tools/run.R workflow doctor` to check programs and hook configuration. Confirm activation
   separately in the host application. Ask before installing software or switching R versions.
3. Run `Rscript --vanilla tools/run.R workflow check`. Without a study plan this checks project files only. A complete
   plan needs the listed inputs, reference outputs and a record of analytic decisions.
4. Run `Rscript --vanilla tools/run.R workflow reproduce`. The workflow copies sources and inputs to a new temporary
   directory, restores R packages from available libraries and the lock using renv, and creates a Python environment
   with `uv sync --locked` for Python studies. Use `Rscript` with normal profile loading and `python` for scripts.
   Keep external software versions in the README. Those programs must be installed separately.
5. Check every reported difference. Each result must first appear at its declared step. The workflow compares it
   immediately and stops on a mismatch. At the end it checks earlier outputs byte for byte and
   compares linked passages with the rebuilt tables. A failure returns a nonzero exit status. The command leaves the
   originals untouched by the comparison. It discards the temporary copy. In personal data mode subprocess output is
   withheld. Diagnose the named step locally.

Research projects and CI require the R version in `renv.lock`. A local teaching example warns about a
different version and continues with the selected R if all inputs match the recorded example paths and
checksums and personal data mode is off. Package versions and results must still match.

The [study plan](study_plan.md#with-project-tools) sets how closely each result must match. For figures whose bytes
vary, check the plotting data separately and record the visual review. Report any remaining differences.

## Review and handover

Test the shared copy in a fresh directory, preferably on another computer (Laurinavichyute et al., 2022,
step 6). After fixing any problems, ask a colleague to run it (Laurinavichyute et al., 2022, step 6).

This skill uses the following handover checklist.

- Record the version, last successful command, result IDs, mismatches and results still unchecked.
- Identify who can grant access and who decides any outstanding questions.
- [Check the archive](archiving.md) with the researcher. For anonymous review,
  [check a separate copy](archiving.md#anonymous-review).
- For revisions, link each reviewer request to the agreed change, affected result IDs and previous values.

## Sources

- Laurinavichyute, A., Yadav, H., & Vasishth, S. (2022). Share the code, not just the data: A case study of the
  reproducibility of articles published in the Journal of Memory and Language under the open data policy. Journal of
  Memory and Language, 125, 104332. [doi:10.1016/j.jml.2022.104332](https://doi.org/10.1016/j.jml.2022.104332). Read as
  the [author manuscript](https://osf.io/preprints/psyarxiv/hf297).
- Sandve, G. K., Nekrutenko, A., Taylor, J., & Hovig, E. (2013). Ten simple rules for reproducible computational
  research. PLOS Computational Biology, 9(10), e1003285.
  [doi:10.1371/journal.pcbi.1003285](https://doi.org/10.1371/journal.pcbi.1003285).
- [Trisovic et al. (2022)](code.md#sources) on comparing outputs.
- [Wilson et al. (2017)](project.md#sources) on organising data, code and results.
