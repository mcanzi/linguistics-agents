# Study plan

The plan lists what a [reproduction](reproducibility.md#run-and-compare) needs and what it should produce. In one
review, six papers lacked a data file the script called and five lacked some code (Laurinavichyute
et al., 2022, p. 18).

## Study inputs and outputs

Identify each dataset version (Hart et al., 2016, rule 6). Record a checksum for the raw data
(Hart et al., 2016, rule 3). List the [software versions](software_versions.md#package-versions),
inputs and commands in order (Sandve et al., 2013, rule 1). This skill uses SHA256 for input files and
allows optional tolerances for CSV results. Record units and reasons for tolerances in the decision log.
Check file names for personal information.

### With project tools

Save `study.json` at the project root. Use [the agreement study](../assets/examples/agreement/study.json)
as a working example. The agent drafts the plan from the actual commands and recorded results. The researcher
checks the data source, decisions, tolerances and sharing permissions.

| Field | Contents |
|---|---|
| `files` | Each source file, configuration file, bibliography and package lock needed to run the study. Include `renv.lock` for R and both `pyproject.toml` and `uv.lock` for Python. |
| `inputs` | Each input path with `source`, `version` (release or collection date) and `sha256`. Use a stable archive identifier when available. |
| `steps` | A named command per step, in execution order. Each command is a JSON array with one string per argument, such as `["quarto", "render", "paper/paper.qmd"]`. |
| `results` | One entry per result ID with `path` and the `step` that produces it. Group values from one file under one ID and identify rows and columns in the manuscript or registration. |
| `hypotheses` | Optional list of [registered hypothesis IDs](preregistration.md) for comparison with `preregistration.csv`. |
| `claims` | Optional links between [manuscript passages and CSV results](writing.md#numbers-and-results). |

Use relative paths and forward slashes. List each file once. Keep intermediate results, cached fits, package
libraries and frozen renders out of the sources. Save the reference outputs after the researcher verifies them.
List figures as results to include them in the comparison. The workflow compares only listed results.
Include the package locks even for commands that pass code directly to R or Python.

Files must match byte for byte by default. For CSV results, specify absolute tolerances by column when the last digits
can vary. With `"atol": {"estimate": 0.00001, "se": 0.000001}`, only those two columns allow numeric differences. Each
named column must occur exactly once. A single number such as `"atol": 0.00001` applies to every numeric cell below the
header, including counts. Headers, row order and all other cells must match as text. Keep identifiers
and exact counts outside the columns with tolerances. The comparison allows for rounding at the boundary.

Run `Rscript --vanilla tools/run.R workflow check --fingerprint data/raw/example.csv` to calculate an input checksum.
For restricted inputs the researcher runs this locally with neutral file names. Keep the identity key separate.
When data change, investigate the difference. Update the version, reason, checksum and affected results together
only after agreement.

## Sources

- [Laurinavichyute et al. (2022)](reproducibility.md#sources) on what stops a reproduction.
- [Hart et al. (2016)](data.md#sources) on checksums and versions of data.
- [Sandve et al. (2013)](reproducibility.md#sources) on recording how every result was produced.
