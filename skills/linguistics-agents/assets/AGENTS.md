# {{title}}

Instructions for coding agents in this project, and for the people who work with them. Agents that read Agent
Skills also use the linguistics-agents skill (version {{version}} set this project up).

## Project

The researcher fills this in, and the agent keeps it current.

- State the research question in one or two sentences.
- Describe what was collected, from whom and how. Identify any personal data.
- Name the main analyses and packages.
- List the collaborators and who decides about the analysis.

## Rules

{{rules}}

## Files

- `analysis/` holds the analysis documents, numbered in the order they run, and {{code}} the code they share.
- `README.md` lists the folders and says how to run the analysis.
- `decisions.md` records each analytic decision with its date, reason and who made it.
- `data/data-dict.yaml` describes every derived data table, column by column.
- `ai_usage.csv` records the tool, version, models and purpose of each session.
- `tools/` holds the checks and hooks. Run `Rscript --vanilla tools/run.R workflow check` to check the project.
