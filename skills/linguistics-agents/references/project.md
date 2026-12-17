# Project layout

Keep each study in its own folder and Git repository with its data, code, package versions and paper.
A later study that reuses the data is a new project, which reads the archived data of the first one
([data.md](data.md)).

## Folders

Keep the existing layout if it works. Discuss proposed changes with the researcher one at a time.
Never move raw data without their agreement.

| Path | Contents |
|---|---|
| `analysis/` | Quarto documents or scripts numbered in execution order, such as `01_preprocessing.qmd`, `02_models.qmd` |
| `R/` or `src/` | functions that more than one document uses |
| `data/raw/` | original files, kept read-only and outside Git |
| `data/` | derived data, each table described in `data/data-dict.yaml` |
| `output/` | tables the code writes, and saved model fits |
| `figures/` | figures the code draws |
| `paper/` | the manuscript and its references |
| `decisions.md` | analytic decisions, with dates, reasons and who made them |
| `ai_usage.csv` | the AI tools, versions and models used, one row per session |

For a Quarto project, add `_quarto.yml` to the project root. The following settings run each document from
that folder and render the documents in the order listed.

```yaml
project:
  execute-dir: project
  render:
    - analysis/01_preprocessing.qmd
    - analysis/02_models.qmd
```

Use paths relative to the project root (`data/raw/recordings.csv`). Keep the working directory fixed.
Absolute paths can reveal the researcher's user name and fail on another computer.

## Names

- Files are named after their content, in lower case with underscores, as in `vowel_formants.csv`,
  `03_duration_models.qmd`. No names after a person, a date or a version (`final_v2.csv`). Git keeps the versions.
- Columns are in snake_case with the unit at the end, as in `f0_hz`, `duration_ms`, `rt_ms`, `intensity_db`,
  `age_years`.
- Each participant or speaker has one project code (`P01`, `S01`), given in the first script that reads the raw
  data. The key that links codes to people stays with the raw data, outside Git, as the ethics approval says.
  Derived tables hold only the codes ([privacy.md](privacy.md)).
- Factor levels are words (`stressed`, `unstressed`), so a table can be read without a codebook.

## README

The README says what the project is, who to contact, which software it needs, and how to get from the raw data to
every table and figure. Keep the instructions current whenever a step,
a package or a data source changes.

## AGENTS.md

`AGENTS.md` at the project root holds the instructions for coding agents and the project's question, data, methods
and people. Fill in its Project section with the researcher. Include the question in one or two sentences, the data
and whether they hold personal data, the main methods and packages, and the people who decide about the analysis.
Keep this file short and move details into the README or `decisions.md`. Update it when the methods change.

## decisions.md

Show the researcher the alternatives and their consequences. Record the date, choice, reason, approver,
registration, results already seen and relevant analysis or result ID. Show the researcher the completed row.

### With project tools

Setup creates the project layout, including `tools/` for checks and hooks, a README and a
[decision record](../assets/decisions.md). Use the same result IDs as in `study.json`.

## Sources

- Wilson, G., Bryan, J., Cranston, K., Kitzes, J., Nederbragt, L., & Teal, T. K. (2017). Good enough practices in
  scientific computing. *PLOS Computational Biology*, 13(6), e1005510. <https://doi.org/10.1371/journal.pcbi.1005510>
