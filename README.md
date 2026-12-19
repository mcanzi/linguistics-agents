# linguistics-agents

Linguistics Agents helps linguists document a study and check whether someone else can reproduce its results.
The skill guides your agent through the study. Your collaborators can run the project scripts without
an agent or an AI account.

## Choosing an edition

| Repository | Contents |
|---|---|
| [linguistics-research](https://github.com/mcanzi/linguistics-research) | Research guides for planning studies, making analytic decisions and reviewing results. You keep the records and run the checks yourself. |
| [linguistics-agents](https://github.com/mcanzi/linguistics-agents) | The same guidance plus project setup, optional checks of the agent's commands, session logs, reproducible examples and scripts to check and archive a study. |

Choose one edition. The skills are named after their repositories.

Both editions cover eye tracking, pupillometry and EEG, including ERP analysis. The guides
link research decisions to methods papers. For example, the ERP guide explains how to choose
electrodes and a time window for an N400 study.

## Example studies

Ask the agent, “Walk me through the simling agreement example. Explain how the rule labels a word, then reproduce
the paper and show me what changes if a count is wrong.”

| Example | Research question | Software for the reference run |
|---|---|---|
| [agreement](skills/linguistics-agents/assets/examples/agreement/README.md) | How often does a rule agree with two simulated pitch accent annotators? | Python and uv |
| [experiment](skills/linguistics-agents/assets/examples/experiment/README.md) | Does the relationship between frequency and reaction time change when we exclude training trials? | R 4.6.2, renv, lme4 and Quarto 1.10.19 |
| [vowels](skills/linguistics-agents/assets/examples/vowels/README.md) | How does vowel duration vary with final consonant voicing? | R 4.6.2, renv, Quarto 1.10.19 and Praat 6.4.67 |

All three studies include CSV exports from [simling](https://github.com/mcanzi/simling) 0.2.0, a dictionary,
analytic decisions, code, expected tables, a figure and a short manuscript. You do not need to install simling.
Each example uses the [project layout](skills/linguistics-agents/references/project.md). Git ignores the
original CSV in `data/raw/`. The example archive includes it so others can reproduce the study.

If your R version differs from the reference version, the workflow warns you and continues with the
examples. Your version must support the recorded packages. The workflow applies the same checks to the results. Research projects and CI require the exact R version in `renv.lock`. The workflow
never installs or switches R.

From the repository root, choose a new folder outside any Git repository.

```sh
python3 skills/linguistics-agents/scripts/new_project.py ../accent-study --example agreement
cd ../accent-study
python3 tools/workflow.py preview
python3 tools/workflow.py doctor
python3 tools/workflow.py check
python3 tools/workflow.py reproduce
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
python3 skills/linguistics-agents/scripts/workflow.py preview ../study
```

The preview shows the files, package setup, command arguments in order and expected results. It works even
when the data are withheld. Review it locally because file names and arguments may be sensitive. Inspect the
scripts, hooks and package sources before trusting the project. Reproduction runs code with your permissions.
The temporary folder keeps copies separate but cannot restrict what the code does.

| Command after `python3 tools/workflow.py` | What it does |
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
`python3 tools/workflow.py check`. It should flag both passages. The workflow checks only linked passages.
Review the links and the interpretation yourself.

`python3 tools/references.py` compares the title and year of each reference in `paper/*.bib` with its DOI
record at doi.org. Only the DOIs leave the computer.

See [Reproduction and replication](skills/linguistics-agents/references/replication.md) for the study plan,
numeric tolerances, access restrictions, archive contents and independent review.

## Privacy and tool support

Active hooks flag common attempts to read personal raw files, alter raw data or commit sensitive columns.
Stage selected files first and run `git commit -m "Message"` separately. The hook checks staged contents
or, with `git commit -a`, tracked changes. It refuses commits with file paths or unrecognised options.
CSV and TSV files need a header on the first line.
With the researcher's agreement, use `mv -n export.csv data/raw/` to import one new file on systems
that support `-n`. Run `python3 tools/workflow.py check --fingerprint data/raw/export.csv` from the
project root to get its checksum without printing its contents.
The checks inspect file names, commands and CSV and TSV headers. Recognised binary tables such as Excel
and Parquet files require [researcher review](skills/linguistics-agents/references/privacy.md).
These checks cannot establish anonymity or prevent every disclosure. Keep identifiers outside the project.
When the agent must have no access to the records, give it invented examples in an environment without the
real files. Review the code and run it yourself outside the agent session. Check any output you plan to share,
including errors and warnings. A hook can block a direct read and still allow a script that prints the same rows.

## Running the tools safely

Back up your project and check the destination folder before setup. Use a new folder for examples.
Setup initialises Git if needed, writes project files, removes write permissions from raw files and
merges the hook settings you request. Setup rejects linked targets and tool name conflicts in an unmanaged folder. An explicit
`--update` replaces managed scripts, including edits you made to them. Review your changes first.

Only enable hooks in a project you trust. They run with your permissions and can read session metadata
from local transcripts and write the project log. Inspect changes to scripts and settings before
running an updated copy. The DOI check contacts an external service. Package restoration can download
and run code. Reproduction executes the commands in the study plan. For an unfamiliar study follow
the [review steps](skills/linguistics-agents/references/replication.md#run-and-compare) first.

Outside the raw data folder, the workflow checks every file in the study plan, even if Git ignores it.
Review the archive list before sharing. Adding a file to `.gitignore` does not exclude it from the archive.

The tests exercise the hook scripts with simulated Claude Code, Codex and Posit Assistant events.
Live activation depends on the application and its trust settings. Confirm a session ID and a new row in
`ai_usage.csv` before relying on logging. In other tools use the guidance and manual logging. A chat without
file access cannot run the local checks.

## Requirements

The project scripts use Git and the Python standard library (3.9 or later). [Git](skills/linguistics-agents/references/git.md)
runs locally. To reproduce an R study, install R and renv. For a
Python study, install uv. The data-dict command line tool (`uv tool install data-dict-yaml`) is optional.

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
| Codex and Posit Assistant | `~/.agents/skills/` |
| A single project | `.agents/skills/` in the project |
| GitHub Copilot | `.github/skills/` in the project |

Codex and Posit Assistant share one copy. To install it from a clone, run these commands.

```sh
git clone https://github.com/mcanzi/linguistics-agents.git
mkdir -p ~/.agents/skills
cp -R linguistics-agents/skills/linguistics-agents ~/.agents/skills/
```

### Claude.ai

1. Download `linguistics-agents.zip` from the latest release.
2. Turn on code execution under Settings > Capabilities.
3. Upload the zip under Plugins > Add > Upload plugin, or under Customize > Skills in the older layout.

## Project files

| Path | Purpose |
|---|---|
| `AGENTS.md` and `README.md` | Project instructions and steps for collaborators |
| `decisions.md` | Alternatives, agreed decisions, reasons, timing and deviations |
| `ai_usage.csv` | Coding assistance, one row per session. Use `python3 tools/ai_log.py disclosure` to summarise it. |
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

After updating the skill, ask the agent to run `new_project.py --update` to update the project tools.

## Tests

The inventory checks for repeated code blocks, unused Python imports and broken local links.
The test suite uses temporary projects. GitHub Actions rebuilds all three examples from extracted archives
on pushes to `main`, pull requests and published releases. A mismatch stops the release job from attaching
the skill zip.

To run the archive tests locally, install uv for agreement. For experiment and vowels, use R with renv,
Quarto and Praat. Put `Rscript`, `quarto` and `praat` on `PATH` and set
`TEST_R_EXAMPLES=1` before running the suite.

Use the [agent trials](tests/scenarios.md) to check how an agent handles research decisions and missing evidence.

```sh
python3 inventory.py --check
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
| Claude Code 2.1.347 | Anthropic Claude Opus 5.5 (`claude-opus-5-5`) | Developed the skill, scripts and tests and drafted the documentation. |
| Codex 0.177.4 | OpenAI GPT-6.3 Astra (`gpt-6.3-astra`) | Reviewed and revised the workflow, built the simling examples, tested reproduction and edited the documentation. |

Both agents edited files and ran commands under the author's direction. The author made the main design
decisions, reviewed and validated the generated material before including it and revised it where necessary.
The author takes responsibility for the content, its accuracy and its licensing.
