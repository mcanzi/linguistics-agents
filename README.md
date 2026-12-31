# linguistics-agents

[![Release](https://img.shields.io/github/v/release/mcanzi/linguistics-agents)](https://github.com/mcanzi/linguistics-agents/releases/latest)

Linguistics Agents helps linguists document a study and check whether someone else can reproduce its results.
The skill guides your agent through the study. Your collaborators can run the project scripts without
an agent or an AI account.

## Choosing an edition

| Repository | Contents |
|---|---|
| [linguistics-research](https://github.com/mcanzi/linguistics-research) | Research guides for planning studies, making analytic decisions and reviewing results. You keep the records and run the checks yourself. |
| [linguistics-agents](https://github.com/mcanzi/linguistics-agents) | The same guidance plus project setup, optional checks of the agent's commands, session logs, reproducible examples and scripts to check and archive a study. |

Choose one edition. The skills are named after their repositories.

The guides follow the work with the data. Some explain a type of data, such as trials, ratings, corpus
counts, transcripts, recordings, gaze or EEG. Others cover coding and agreement between annotators, and
the analyses these data need, such as mixed models for binary and ordered responses, curves over time and
Bayesian inference. They apply across the fields of linguistics. Each guide covers one topic, links to related
guides and names the papers or documentation behind its advice.

## Example studies

Ask the agent, “Walk me through the simling agreement example. Explain how the rule labels a word, then reproduce
the paper and show me what changes if a count is wrong.”

| Example | Research question | Software for the reference run |
|---|---|---|
| [agreement](skills/linguistics-agents/assets/examples/agreement/README.md) | How often does a rule agree with two simulated pitch accent annotators? | R 4.6.2 and renv |
| [experiment](skills/linguistics-agents/assets/examples/experiment/README.md) | Does the relationship between frequency and reaction time change when we exclude training trials? | R 4.6.2, renv, lme4 and Quarto 1.10.19 |
| [vowels](skills/linguistics-agents/assets/examples/vowels/README.md) | How does vowel duration vary with final consonant voicing? | R 4.6.2, renv, Quarto 1.10.19 and Praat 6.4.67 |

All three studies include CSV exports from [simling](https://github.com/mcanzi/simling) 0.2.0, a dictionary,
analytic decisions, code, expected tables, a figure and a short manuscript. You do not need to install simling.
Each example uses the [project layout](skills/linguistics-agents/references/project.md). Git ignores the
original CSV in `data/raw/`. The example archive includes it so others can reproduce the study.

All three examples use R and share `renv.lock`. The agreement analysis uses base R. The lockfile also
includes packages for the other two examples. If you have a different R version, the workflow warns you
and continues with the same package and result checks. Research projects and CI require the R version
in `renv.lock`. The workflow never installs or switches R.

Install the [required software](#requirements) and choose a new folder outside any Git repository.
Start at the repository root.

```sh
Rscript --vanilla skills/linguistics-agents/scripts/run.R new_project ../accent-study --example agreement
cd ../accent-study
Rscript --vanilla tools/run.R workflow preview
Rscript --vanilla tools/run.R workflow doctor
Rscript --vanilla tools/run.R workflow check
Rscript --vanilla tools/run.R workflow reproduce
```

Compare the agreement rates in `paper/paper.md` and `figures/agreement.svg` with `output/agreement.csv`.
The two simulated coders agree more often with each other than either agrees with the rule.
In a copy of the project, change a count in the table and run `reproduce` again.
The report should flag the table. You can still inspect the reference files.

## Working on your own study

You decide which data to include, how to analyse them and how to handle departures from the registration.
The agent records your decisions and writes the code that generates the results. Ask it to prepare `study.json`
from the commands, inputs and outputs of a completed analysis.

For a study someone sent you, start from a trusted copy of this repository. Replace `../study` with the
folder containing their `study.json` and `tools/config.json`.

```sh
Rscript --vanilla skills/linguistics-agents/scripts/run.R workflow preview ../study
```

The preview shows the files, package setup, command arguments in order and expected results. It works even
when the data are withheld. Review it locally because file names and arguments may be sensitive. Inspect the
scripts, hooks and package sources before trusting the project. Reproduction runs code with your permissions.
The temporary folder keeps the copies separate. It cannot restrict what the code does.

| Command after `Rscript --vanilla tools/run.R workflow` | What it does |
|---|---|
| `preview` | Reads the plan and settings without running study commands, restoring packages or opening input data. |
| `doctor` | Checks project tools, requested hook settings and required programs. |
| `check` | Checks project files, session purposes, package versions and data documentation. If you have a study plan, it also checks input hashes, expected files and the decision record. |
| `reproduce` | Compares each result with its reference file at the step that produces it and checks for later changes. |
| `archive` | Lists files for review. Add `--output study.zip` to prepare a local copy, or `--anonymous` to find names, email addresses and paths that identify the authors before anonymous review. |

### Checking hypotheses and reported values

For a [registered study](skills/linguistics-agents/references/preregistration.md), list the original hypothesis IDs
in `study.json` and include `preregistration.csv` in its source files. The check reports missing hypotheses,
unknown result IDs and departures without a dated entry in `decisions.md`.

To check [reported values](skills/linguistics-agents/references/writing.md#numbers-and-results), link passages
of a rendered Markdown or text manuscript to CSV rows. The experiment example links the sample size, model
estimates and sensitivity analysis. Try swapping the two percentages in a copy of `paper/paper.md` and run
`Rscript --vanilla tools/run.R workflow check`. It should flag both passages. The workflow checks only linked passages.
Review the links and the interpretation yourself.

`Rscript --vanilla tools/run.R references` compares the title and year of each reference in `paper/*.bib` with its DOI
record at doi.org. The lookup sends the DOI and omits query parameters and fragments from DOI links.

Use the [reproduction guide](skills/linguistics-agents/references/reproducibility.md) to check existing results
and to plan a [replication](skills/linguistics-agents/references/replication.md).
Follow the [archiving guide](skills/linguistics-agents/references/archiving.md) to review and deposit the files.

## Privacy and tool support

Active hooks flag common attempts to read personal raw files, alter raw data or commit sensitive columns.
For [local analysis with Pi](skills/linguistics-agents/references/setup.md#local-analysis-with-pi), add
`--harness pi` at setup. You can stay online and use any local model provider. Before approving access
for a session, check that the server runs the model on your computer. A local address can forward requests,
and saved conversations may contain personal data. Keep `personal_data` enabled. Raw data stay read-only
and the same checks apply to commits and archives. Other agents and Pi sessions without approval keep
the default restrictions.

Stage selected files first and run `git commit -m "Message"` separately. The hook checks staged contents
or, with `git commit -a`, tracked changes. It refuses commits with file paths or unrecognised options.
CSV and TSV files need a header on the first line.
With the researcher's agreement, use `mv -n export.csv data/raw/` to import one new file on systems
that support `-n`. Run `Rscript --vanilla tools/run.R workflow check --fingerprint data/raw/export.csv` from the
project root to get its checksum without printing its contents.
The checks inspect file names, commands and CSV and TSV headers. Recognised binary tables such as Excel
and Parquet files require [researcher review](skills/linguistics-agents/references/personal_data.md).
These checks cannot establish anonymity or prevent every disclosure. Keep identifiers outside the project.
When the agent must have no access to the records, give it invented examples in an environment without the
real files. Review the code and run it yourself outside the agent session. Check any output you plan to share,
including errors and warnings. A hook can block a direct read and still allow a script that prints the same rows.

## Running the tools safely

Back up your project and check the destination folder before setup. Use a new folder for examples.
Setup initialises Git if needed, writes project files, removes write permissions from raw files and
merges the hook settings you request. Choose the real project folder and check where its parent folders lead.
Setup rejects a link as the destination or a managed target and refuses tool name conflicts in an unmanaged folder.
It stops if an existing `tools/config.json` lacks a nonempty `skill_version`. An explicit `--update` replaces
managed scripts, including edits you made to them. Review your changes first. Setup saves the new settings last.
If an update fails, resolve the reported problem and rerun it before starting a session.

Only enable hooks in a project you trust. They run with your permissions and can read session metadata
from local transcripts and write the project log. Inspect changes to scripts and settings before
running an updated copy. The DOI check contacts an external service. Package restoration can download
and run code. The workflow directs renv to the temporary copy and clears inherited uv project paths.
Reproduction runs the commands in the study plan. For an unfamiliar study, follow
the [review steps](skills/linguistics-agents/references/reproducibility.md#run-and-compare) first.

Outside the raw data folder, the workflow checks every file in the study plan, even if Git ignores it.
Review the archive list before sharing. Adding a file to `.gitignore` does not exclude it from the archive.

[Activate and test the hooks](skills/linguistics-agents/references/setup.md#project-checks)
in each application. Confirm a new row in `ai_usage.csv` after the first message of a new session.
Other tools can use the guidance and manual logging. A chat without file access cannot run the checks.

## Requirements

The project checks and bundled analyses use R. Pi calls the checks from JavaScript and Hermes Agent
from its own Python environment.
Install R 4.2 or later and
[Git](skills/linguistics-agents/references/git.md), then follow the
[package setup instructions](skills/linguistics-agents/references/setup.md).
Use renv to reproduce R studies. For a study with its own Python analysis, install uv.
The data-dict command line tool (`uv tool install data-dict-yaml`) is optional.

## Installation

You can install the skill without a GitHub account.

### Claude Code

```sh
claude plugin marketplace add mcanzi/linguistics-agents
claude plugin install linguistics-agents@linguistics-agents
```

### Copying the skill folder

Copy the skill folder from a clone of the repository or extract it from the latest release of `linguistics-agents.zip`.

| Tool or scope | Destination |
|---|---|
| Claude Code | `~/.claude/skills/` |
| Codex, Pi and Posit Assistant | `~/.agents/skills/` |
| Hermes Agent | `~/.hermes/skills/` in the default profile |
| A single project | `.agents/skills/` in the project |
| GitHub Copilot | `.github/skills/` in the project |

Codex, Pi and Posit Assistant share one copy. To install it from a clone, run these commands.

```sh
git clone https://github.com/mcanzi/linguistics-agents.git
mkdir -p ~/.agents/skills
cp -R linguistics-agents/skills/linguistics-agents ~/.agents/skills/
```

### Project checks

From the repository root, choose the agents you use. For example, to prepare a study for two agents, run

```sh
Rscript --vanilla skills/linguistics-agents/scripts/run.R new_project ../study --harness hermes --harness pi
```

Add `--update` for an existing study. See the [setup guide](skills/linguistics-agents/references/setup.md#project-checks)
for all five choices. [Hermes Agent](skills/linguistics-agents/assets/hooks/linguistics-agents/README.md)
requires a separate plugin in your profile. Setup leaves your profile unchanged. Even with a local model,
keep personal data out of Hermes.

### Claude.ai

1. Download `linguistics-agents.zip` from the latest release.
2. Turn on code execution under Settings > Capabilities.
3. Upload the zip under Plugins > Add > Upload plugin, or under Customize > Skills in the older layout.

### Updating a project

Make a copy of the study. From the repository root, update the tools in the copy.

```sh
Rscript --vanilla skills/linguistics-agents/scripts/run.R new_project ../study-copy --update
```

Setup replaces the previous project hooks and keeps unrelated hooks, existing Markdown files and
Python scripts. Update the Hermes plugin separately. Review any old commands in the study instructions. Use `Rscript --vanilla tools/run.R`
followed by the command name, for example `workflow check`.

## Project files

| Path | Purpose |
|---|---|
| `AGENTS.md` and `README.md` | Project instructions and steps for collaborators |
| `decisions.md` | Alternatives, agreed decisions, reasons, timing and deviations |
| `ai_usage.csv` | Coding assistance, one row per session. Use `Rscript --vanilla tools/run.R ai_log disclosure` to summarise it. |
| `data/data-dict.yaml` | Definitions of derived tables and their columns. The examples also describe their simulated inputs. |
| `study.json` | Input provenance, source files, commands and result IDs, added when the analysis is ready |
| `tools/` | Scripts and settings. The researcher reviews privacy exceptions. |

When model responses become data, use the separate [research instrument
workflow](skills/linguistics-agents/references/llms.md). The [skill](skills/linguistics-agents/SKILL.md) links to
the methods guides and templates.

## Using the skill

Try one of these requests.

- "Set up my computer for research projects with you."
- "Start a new project for my study of vowel reduction in Italian. The recordings are in ~/Downloads/recordings."
- "Adopt this folder as a project. It has R scripts and raw data from a Prolific experiment."
- "My model gives a convergence warning. What are the options?"
- "Write the statement on AI use for the paper."

The skill asks for the title, analysis language, tools in use and whether the raw data include personal information.
Quarto is the recommended [manuscript format](skills/linguistics-agents/references/writing.md#manuscript-format)
and the default for new projects. Inline code updates results when you render the paper, and one source can
produce Word, PDF or Markdown. To choose another format, pass `--manuscript word`, `--manuscript latex` or
`--manuscript markdown` at setup. If you write directly in Word, check the numbers manually.
Word cannot run inline R or Python code, and the workflow cannot check passages in `.docx` files.

## Tests

The R inventory checks for repeated code blocks, broken local links and missing guide entries.
It builds the guidance edition and checks its links and guide index too. To compare a checkout
with that build, run `Rscript --vanilla inventory.R --check --guidance ../linguistics-research`.
The test suite uses temporary projects. GitHub Actions rebuilds all three examples from extracted archives
on pushes to `main`, pull requests and published releases. A mismatch stops the release job from attaching
the skill zip.

The tests use Python 3.9 or later and check for unused imports. To rebuild all three example archives,
install renv, put `Rscript`, `quarto` and `praat` on `PATH` and set `TEST_R_EXAMPLES=1`.
Install uv to test how the workflow handles researchers’ Python projects.

Use the [agent trials](tests/scenarios.md) to check how an agent handles research decisions and missing evidence.

```sh
Rscript --vanilla inventory.R --check
python3 -m unittest
```

## Citation

See `CITATION.cff`.

## Licence

MIT © Massimiliano Canzi.

## AI use

The author used two coding agents to develop this repository.

| Agent | Model | Work |
|---|---|---|
| Claude Code 2.1.358 | Anthropic Claude Opus 5.5 (`claude-opus-5-5`) and Claude Opus 5.6 (`claude-opus-5-6`) | Developed the skill, scripts and tests and drafted the documentation. |
| Codex 0.179.0 | OpenAI GPT-6.3 Astra (`gpt-6.3-astra`) | Reviewed and revised the workflow, built the simling examples, tested reproduction and edited the documentation. |

Both agents edited files and ran commands under the author's direction. The author made the main design
decisions, reviewed and validated the generated material before including it and revised it where necessary.
The author takes responsibility for the content, its accuracy and its licensing.
