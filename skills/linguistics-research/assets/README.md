# {{title}}

Describe the study, research question and data in one paragraph. Include a contact and a link to the results.

## Structure

| Path | Holds |
|---|---|
| `analysis/` | Quarto documents, numbered in the order they run (`01_preprocessing.qmd`, `02_models.qmd`) |
| {{code}} | functions that several documents share |
| `data/` | derived data, described in `data/data-dict.yaml` |
| `data/raw/` | original files, kept read-only and outside Git |
| `output/` | tables the code writes |
| `figures/` | figures the code draws |
| `paper/` | the manuscript and its references |
| `tools/` | checks and hooks for coding agents |
| `decisions.md` | analytic decisions, with dates and reasons |
| `ai_usage.csv` | the AI tools, versions and models used, one row per session |

## Requirements

List the software and versions the analysis needs. See {{lock}} for the package versions.

## Running

List the commands in order and the expected outputs. Record them in `study.json` alongside input checksums.
Identify which registered hypotheses and manuscript passages the workflow checks and which need manual review.
From a trusted copy of the skill, run `python3 scripts/workflow.py preview FOLDER` with this project's path.
Inspect the listed commands, source files, package sources and project tools before running them.
Run `python3 tools/workflow.py doctor` and `python3 tools/workflow.py check` from this folder.
After reviewing the code, use `python3 tools/workflow.py reproduce` to compare with the saved results.
Use `python3 tools/workflow.py archive` to preview a package. Review all listed files before sharing.

## Data

Describe the source, access conditions, licence and archive for the raw data.

## Licence

## AI usage

Describe each tool and its purpose. Run `python3 tools/ai_log.py disclosure` to summarise `ai_usage.csv`.
