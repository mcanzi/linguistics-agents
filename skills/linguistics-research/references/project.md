# Project layout

Keep each study in its own folder and Git repository with its data, code, package versions and paper.
A later study that reuses the data is a new project, which reads the archived data of the first one
([data.md](data.md)).

## Folders

`new_project.py` creates this layout. An existing project that works keeps its own layout. Propose changes to it with the
researcher, one at a time, and never move raw data without their agreement.

| Path | Holds |
|---|---|
| `analysis/` | Quarto documents, numbered in execution order, such as `01_preprocessing.qmd`, `02_models.qmd` |
| `R/` or `src/` | functions that more than one document uses |
| `data/raw/` | original files, kept read-only and outside Git |
| `data/` | derived data, each table described in `data/data-dict.yaml` |
| `output/` | tables the code writes, and saved model fits |
| `figures/` | figures the code draws |
| `paper/` | the manuscript and its references |
| `tools/` | the checks and hooks of this skill |
| `AGENTS.md` | instructions for coding agents, and the project's question, data, methods and people |
| `decisions.md` | analytic decisions, with dates, reasons and who made them |
| `ai_usage.csv` | the AI tools, versions and models used, one row per session |

A project that uses Quarto gets a `_quarto.yml` in its root, which runs every document from the project root and
renders them in order.

```yaml
project:
  execute-dir: project
  render:
    - analysis/01_preprocessing.qmd
    - analysis/02_models.qmd
```

Paths in code are then relative to the project root (`data/raw/recordings.csv`). Code never changes the working
directory and never uses absolute paths, which hold the researcher's user name and break on every other computer.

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
every table and figure. The template from `new_project.py` has these sections. Keep them current whenever a step,
a package or a data source changes.

## AGENTS.md

Fill in its Project section with the researcher. Include the question in one or two sentences, the data and whether they
hold personal data, the main methods and packages, and the people who decide about the analysis. Keep this file short and move details into the README or `decisions.md`. Update it when the methods
change.

## decisions.md

Use the [decision record](../assets/decisions.md). Show the researcher the alternatives and their consequences.
After agreement, record the decision and link it to the relevant analysis or result in `study.json`.
Show the researcher the completed row.

## Sources

- Wilson, G., Bryan, J., Cranston, K., Kitzes, J., Nederbragt, L., & Teal, T. K. (2017). Good enough practices in
  scientific computing. *PLOS Computational Biology*, 13(6), e1005510. <https://doi.org/10.1371/journal.pcbi.1005510>
