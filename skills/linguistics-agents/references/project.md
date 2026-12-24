# Project layout

Wilson et al. (2017, 4a) suggest grouping work by how much data and code it shares. They recommend a separate
directory for each project (Wilson et al., 2017, 4a) and [version control](git.md#everyday-commands) for its
history (Wilson et al., 2017, 5h). For reuse of archived data, see [citing data](data_citation.md).

## Folders

The table gives this skill’s default layout. Keep an existing layout if it works. Discuss proposed changes
with the researcher and ask before moving raw files.

| Path | Contents |
|---|---|
| `analysis/` | Quarto documents or scripts numbered in execution order, such as `01_preprocessing.qmd`, `02_models.qmd` |
| `R/` or `src/` | [shared functions](code.md#readable-code) for several documents |
| `data/raw/` | original files, kept read-only and outside Git |
| `data/` | derived data, each table described in `data/data-dict.yaml` |
| `output/` | tables the code writes, and saved model fits |
| `figures/` | figures the code draws |
| `paper/` | the manuscript and its references |
| `decisions.md` | analytic decisions, with dates, reasons and who made them |
| `ai_usage.csv` | [AI use](transparency.md#the-log), one row per session |

For a Quarto project, add `_quarto.yml` to the project root. The following settings run each document from
that folder and render the documents in the order listed.

```yaml
project:
  execute-dir: project
  render:
    - analysis/01_preprocessing.qmd
    - analysis/02_models.qmd
```

Use paths relative to the project root, such as `data/raw/recordings.csv`, to avoid depending on a particular
file system (Trisovic et al., 2022, “Best Practices and Recommendations”).

## Names

- Wilson et al. (2017, 4f) advise against numbering files because the order can change.
- Use descriptive variable names and category labels (Wilson et al., 2017, 1c).
- Keep identifiers and their spelling consistent across tables (Wilson et al., 2017, 1f).
- Record measurement units separately from numeric values (Wilson et al., 2017, 1d).

This skill uses lower case and underscores, includes units in column names (`duration_ms`) and numbers scripts
that run in sequence (`03_duration_models.qmd`). It uses [participant codes](personal_data.md#how-projects-handle-personal-data)
such as `P01` in derived tables.

## README

Describe the project, give contact details and include an example command (Wilson et al., 2017, 3a).
List software requirements (Wilson et al., 2017, 2g). Record how to produce each result from its inputs
([Sandve et al., 2013, rule 1](reproducibility.md#sources)). Map column names to the variables in the
paper (Laurinavichyute et al., 2022, step 4). In three papers the missing correspondence was the main
obstacle to reproduction (Laurinavichyute et al., 2022, p. 19).

## AGENTS.md

`AGENTS.md` at the project root holds the instructions for coding agents and the project's question, data, methods
and people. Fill in its Project section with the researcher. Include the question in one or two sentences, the data
and whether they hold personal data, the main methods and packages, and the people who decide about the analysis.
Keep this file short and move details into the README or `decisions.md`. Update it when the methods change.

Claude Code reads `AGENTS.md` from version 2.1.277, and by default only if neither the project folder nor a folder
above it has a `CLAUDE.md` or `CLAUDE.local.md`
([Claude Code documentation](https://code.claude.com/docs/en/memory)). In a project that has one, ask the researcher
to add the line `@AGENTS.md` to it.

## decisions.md

This skill asks the agent to show the researcher the alternatives and their consequences. Record
the date, choice, reason, approver, registration, results already seen and relevant analysis or result ID.
Show the researcher the completed row.

### With project tools

Check the [software requirements](setup.md#software) first. Setup creates the project layout, including `tools/` for
checks and hooks, a README and a [decision record](../assets/decisions.md). Use the same result IDs as in
`study.json`.

## Sources

- Wilson, G., Bryan, J., Cranston, K., Kitzes, J., Nederbragt, L., & Teal, T. K. (2017). Good enough practices in
  scientific computing. PLOS Computational Biology, 13(6), e1005510. <https://doi.org/10.1371/journal.pcbi.1005510>
- [Sandve et al. (2013)](reproducibility.md#sources) on tracing each result to the code and data behind it.
- [Laurinavichyute et al. (2022)](reproducibility.md#sources) on what kept others from repeating published analyses.
- [Trisovic et al. (2022)](code.md#sources) on errors in shared code.
