# linguistics-agents <img src=".claude-plugin/icon.png" align="right" height="139" alt="linguistics-agents logo, three sifakas at a desk with a book and a laptop showing a waveform, with baobabs under the night sky" />

Linguistics Agents helps linguists document a study and check whether someone else can reproduce its results.
The linguistics-research skill guides the agent. Each project includes scripts that collaborators can run
without an agent or an AI account.

## Try a study

Ask the agent, “Walk me through the simling agreement example. Explain how the rule labels a word, then reproduce
the paper and show me what changes if a count is wrong.”

| Example | Research question | Software used here |
|---|---|---|
| [agreement](skills/linguistics-research/assets/examples/agreement/README.md) | How often does a rule agree with two simulated pitch accent annotators? | Python and uv |
| [experiment](skills/linguistics-research/assets/examples/experiment/README.md) | Does the relationship between frequency and reaction time change when we exclude training trials? | R 4.6.2, renv, lme4 and Quarto 1.10.19 |
| [vowels](skills/linguistics-research/assets/examples/vowels/README.md) | How does vowel duration vary with final consonant voicing? | R 4.6.2, renv, Quarto 1.10.19 and Praat 6.4.67 |

All three studies include CSV exports from [simling](https://github.com/mcanzi/simling) 0.2.0, a dictionary,
analytic decisions, code, expected tables, a figure and a short manuscript. You can try them without installing simling.
Each example uses the [project layout](skills/linguistics-research/references/project.md). Git ignores the
original CSV in `data/raw/`. The example archive includes it so others can reproduce the study.

You can try the R examples with your current R version. If it differs from the reference version, the
workflow warns you and continues. The recorded packages must still work with your R version, and the same
result checks apply. Research projects and CI require the exact R version in `renv.lock`. The workflow
never installs or switches R.

From the repository root, choose a new folder outside any Git repository.

```sh
python3 skills/linguistics-research/scripts/new_project.py ../accent-study --example agreement
cd ../accent-study
python3 tools/workflow.py preview
python3 tools/workflow.py doctor
python3 tools/workflow.py check
python3 tools/workflow.py reproduce
```

Compare the agreement rates in `paper/paper.md` and `figures/agreement.svg` with `output/agreement.csv`.
The two simulated coders agree more often with each other than either agrees with the rule.
In a disposable copy, change a count and run
`reproduce` again. The report should flag the table. The reference files remain available for inspection.

## Working on your own study

The researcher decides how to select data, analyse them and handle departures from the registration. The agent
records those decisions and writes code that generates the reported results. Ask it to prepare `study.json`
from the commands, inputs and outputs of a completed analysis.

For a study someone sent you, start from a trusted copy of this repository. Replace `../study` with the
folder containing their `study.json` and `tools/config.json`.

```sh
python3 skills/linguistics-research/scripts/workflow.py preview ../study
```

The preview shows the files, package setup, command arguments in order and expected results. It works even
when the data are withheld. Review it locally because file names and arguments may be sensitive. Inspect the
scripts, hooks and package sources before trusting the project. Reproduction runs code with your permissions.
The temporary folder keeps copies separate but cannot restrict what the code does.

| Command after `python3 tools/workflow.py` | What it checks |
|---|---|
| `preview` | Reads the plan and settings without running study commands, restoring packages or opening input data. |
| `doctor` | Project tools, requested hook settings and required programs |
| `check` | Project files, session purposes, package pins and data documentation. With a study plan it also checks input hashes, expected files and the decision record. |
| `reproduce` | Compares each result with its reference file at the step that produces it and checks for later changes. |
| `archive` | Lists files for review. Add `--output study.zip` to prepare a local copy, or `--anonymous` to find names, email addresses and paths that identify the authors before anonymous review. |

### Checking hypotheses and reported values

For a [registered study](skills/linguistics-research/references/preregistration.md), list the original hypothesis IDs
in `study.json` and include `preregistration.csv` in its source files. The check reports missing hypotheses,
unknown result IDs and departures without a dated entry in `decisions.md`.

To check [reported values](skills/linguistics-research/references/writing.md#numbers-and-results), link passages
of a rendered Markdown or text manuscript to CSV rows. The experiment example links the sample size, model
estimates and sensitivity analysis. Try swapping the two percentages in a copy of `paper/paper.md` and run
`python3 tools/workflow.py check`. It should flag both passages. Only linked passages are checked.
The researcher reviews the links and the interpretation.

`python3 tools/references.py` compares the title and year of each reference in `paper/*.bib` with the record of
its DOI at doi.org. Only the DOIs leave the computer.

See [Reproduction and replication](skills/linguistics-research/references/replication.md) for the study plan,
numeric tolerances, access restrictions, archive contents and independent review.

## Privacy and tool support

Active hooks flag common attempts to read personal raw files, alter raw data or commit sensitive columns.
The checks inspect file names, commands and CSV and TSV headers. Recognised binary tables such as Excel
and Parquet files require [researcher review](skills/linguistics-research/references/privacy.md).
The checks cannot establish that data are anonymous or
prevent every disclosure. Keep identifiers outside the project. Have the researcher review what the model can
see, including script output, before using an agent with confidential material.

Setup stops if a symbolic link redirects a folder or file it manages. The workflow checks files listed
in the study plan outside the raw data folder even when Git ignores them. Review the archive list before
sharing. Adding a file to `.gitignore` does not exclude it from the archive.

The tests exercise the hook scripts with simulated Claude Code, Codex and Posit Assistant events.
Live activation depends on the application and its trust settings. Confirm a session ID and a new row in
`ai_usage.csv` before relying on logging. In other tools use the guidance and manual logging. A chat without
file access cannot run the local checks.

## Requirements

The project scripts use Git and the Python standard library (3.9 or later). Git runs locally, and a GitHub account is
optional ([Git](skills/linguistics-research/references/git.md)). To reproduce an R study, install R and renv. For a
Python study, install uv. The data-dict command line tool (`uv tool install data-dict-yaml`) is optional.

## Installing

None of these routes needs a GitHub account.

### Claude Code

```sh
claude plugin marketplace add mcanzi/linguistics-agents
claude plugin install linguistics-research@linguistics-agents
```

### Copying the skill folder

Copy the skill folder from a clone of the repository or extract it from the latest release of `linguistics-research.zip`.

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
cp -R linguistics-agents/skills/linguistics-research ~/.agents/skills/
```

### Claude.ai

1. Download `linguistics-research.zip` from the latest release.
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
workflow](skills/linguistics-research/references/llms.md). The [skill](skills/linguistics-research/SKILL.md) links to
the methods guides and templates.

## Using the skill

Try one of these requests.

- "Set up my computer for research projects with you."
- "Start a new project for my study of vowel reduction in Italian. The recordings are in ~/Downloads/recordings."
- "Adopt this folder as a project. It has R scripts and raw data from a Prolific experiment."
- "My model gives a convergence warning. What are the options?"
- "Write the statement on AI use for the paper."

The skill asks for the title, analysis language, tools in use and whether the raw data include personal information.
Quarto is the recommended [manuscript format](skills/linguistics-research/references/writing.md#manuscript-format)
and the default for new projects. Inline code updates results when you render the paper, and one source can
produce Word, PDF or Markdown. To choose another format, pass `--manuscript word`, `--manuscript latex` or
`--manuscript markdown` at setup. If you write directly in Word, check the numbers manually.
Word cannot run inline R or Python code, and the workflow cannot check passages in `.docx` files.

After a new version of the skill, ask the agent to update the project's tools. It runs
`new_project.py --update`.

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
