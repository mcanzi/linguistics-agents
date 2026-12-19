# Reproduction and replication

Ask whether the researcher wants to reproduce the original analysis, reanalyse the same observations with
different choices, or repeat the study with new observations. Preserve the original specification in all three
cases. Give new analyses and replications their own result IDs. For new observations, start a separate project
and record changes to the population, instruments and procedure.

## Replicating a measurement

Identify which decisions must match for the new contrast to answer the original question.
For example, compare the [ERP task](eeg.md#a-word-pair-experiment), reference, exclusions,
retained trials and noise before interpreting a change in amplitude. Kappenman et al. (2021,
sections 3.4 and 4, [sources](eeg.md#sources)) provide comparisons for specific tasks in young
adults. Their noise estimates are informative only alongside the population and procedure.

If the original analysis selected a region or window after inspecting results, distinguish
a test of that fixed choice on new data from repeating the search. Specify which claim the
replication tests and how the [decision rule](preregistration.md#linking-a-prediction-to-a-decision)
accounts for the search.

## Study inputs and outputs

Record input paths, sources, versions and SHA256 checksums. List the software versions, source files,
commands in order and expected outputs with their units and tolerances. Use neutral file names.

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
Declare figures as results if they should be compared. The workflow compares only listed results.

Run `python3 tools/workflow.py check --fingerprint data/raw/example.csv` to calculate an input checksum.
For restricted inputs the researcher runs this locally with neutral file names. Keep the identity key separate.
When data change, investigate the difference. Update the version, reason, checksum and affected results together
only after agreement.

## Run and compare

Inspect the commands, package sources and scripts before running anything. A temporary folder does
not isolate code from the computer. Work on a copy. For unfamiliar code use a separate environment
without signed-in accounts or access to personal files. Compare each new output with the original at the
step that produced it. Check row order, units, numerical tolerances and figures. Record any mismatch.

### With project tools

1. From a trusted copy of the skill, run `python3 scripts/workflow.py preview FOLDER` with the study folder.
   The preview reads the settings and plan without running the project's tools or opening the input data.
   Inspect the package sources, commands, scripts and hooks before trusting the project. They run with your
   permissions even in a temporary folder. For confidential studies, have the researcher preview and run
   the workflow locally and share a reviewed report. File names and command arguments can identify people.
2. Run `python3 tools/workflow.py doctor` to check programs and hook configuration. Confirm activation
   separately in the host application. Ask before installing software or switching R versions.
3. Run `python3 tools/workflow.py check`. Without a study plan this checks project files only. A complete plan
   needs the listed inputs, reference outputs and a record of analytic decisions.
4. Run `python3 tools/workflow.py reproduce`. The workflow copies sources and inputs to a new temporary directory,
   restores R packages from available libraries and the lock using renv, and creates a Python environment with
   `uv sync --locked` for Python studies. Use `Rscript` with normal profile loading and `python` for scripts.
   Keep external software versions in the README. Those programs must be installed separately.
5. Check every reported difference. Each result must first appear at its declared step. The workflow compares
   it immediately and stops on a mismatch. At the end it checks that earlier outputs still have the same bytes
   and checks linked passages against the rebuilt tables. A failure returns a nonzero exit status.
   The command leaves the originals untouched by the comparison. It discards the temporary copy.
   In personal data mode subprocess output is withheld. Diagnose the named step locally.

Research projects and CI require the R version in `renv.lock`. A local teaching example warns about a
different version and continues with the selected R if all inputs match the recorded example paths and
checksums and personal data mode is off. Package versions and results must still match.

Files must match byte for byte by default. For numeric CSVs the researcher may specify an absolute tolerance
such as `"atol": 0.00001` on the result. Document the reason and unit. The tolerance applies to every numeric cell after
the header. Keep identifiers that require exact matching in a separate result or use exact comparison.
Headers, row order and other text must match. For figures whose bytes vary, check the plotting data separately
and record the visual review. Report any remaining differences.

## Archive and review

Review the proposed files and their metadata with the researcher. Check permissions, licences and consent.
Exclude restricted data and explain how authorised researchers can obtain them. Extract the archive into
a fresh folder and check the results again. Use the [archiving guide](reproducibility.md#archiving).

### With project tools

Run `python3 tools/workflow.py archive` to inspect the proposed list. Supply `LICENSE` and the project's
README. Review the decision log, AI log, settings, dictionary, input names and every file listed in the plan.
The archive includes every listed file outside the configured raw folder, even if Git ignores it.
The workflow checks those files for possible personal data. Review their contents before sharing.
The archive omits raw files except for the simulated inputs supplied with the examples. For these,
`new_project.py` records the original paths and checksums under `example_inputs` in `tools/config.json`.
Both must match and personal data mode must be off.
The plan itself is included, so use neutral identifiers. Include approved registration and instrument records
in `files`. Record access instructions for omitted data. Resolve missing consent or licensing before sharing.

Run `python3 tools/workflow.py archive --output study.zip` to create a new local file. No upload takes place.
[reproducibility.md](reproducibility.md#archiving) says where to upload it.
Extract it elsewhere and repeat the reproduction command. For restricted studies the authorised researcher
supplies the omitted inputs. Provide a separate simulated example with its own checksums and expected results.
State exactly which run reproduced the findings and which only tested the code.

## Collaboration

- When joining, note the commit or archive version. Follow the README in a fresh directory before changing
  anything. Ask who approves decisions. Record missing dependencies, inaccessible inputs and mismatches.
- For handover, give the next person the exact version, last successful command, result IDs, unresolved
  decisions and who can grant access. Keep research context in project files.
- For independent review, reproduce first. Check each published claim against the relevant output, exclusions,
  registration and code. Record discrepancies before trying alternative models.
- For anonymous review, prepare a separate permitted copy. Review document properties, paths, acknowledgements,
  metadata, log identifiers, links and licences. Preserve required attribution. Check binary documents and the extracted copy by hand.
- For revisions, link each reviewer request to the agreed change, affected result IDs and previous values.
  Preserve the submitted version and rerun affected analyses before comparing the two manuscripts.

### With project tools

In a separate copy run `python3 tools/workflow.py archive --anonymous` to locate Git names, emails,
remote owners, home paths, citation authors and terms supplied with `--hide`. Review unreadable files manually.

## Independent usability trial

Ask a linguist unfamiliar with the project to complete a simulated study with the skill. Have a second
person reproduce the archive on a different computer. Record operating system, tool versions, steps requiring
help and any mismatch. Have each person change one reference value in a disposable copy and locate the failed
comparison. Record whether they can distinguish a successful execution from a matched result. Resolve failures
and repeat the trial before describing the workflow as independently validated.
