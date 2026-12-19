---
name: linguistics-agents
description: Help linguists set up, document and reproduce research projects. Use for studies, datasets, corpora, experiments, recordings, annotations, statistical analyses and papers, including projects with ai_usage.csv or tools/config.json. Guides software setup, Git, privacy, AI disclosure, data dictionaries, analysis decisions and archiving. Covers speech, fieldwork, typology, qualitative and multilingual research, model outputs as data, preregistration, power and replication.
license: MIT
metadata:
  version: "0.5.0"
  repository: https://github.com/mcanzi/linguistics-agents
---

# Linguistics research with a coding agent

The researcher is responsible for the study. Help others with access to the data reproduce the results and see
who made each decision, which tools they used and what they checked. Explain unfamiliar commands the first time
you use them. Before installing software or changing many files, explain what the command will do.

## Rules

`new_project.py` copies these rules into `AGENTS.md` for new projects. They also apply to existing projects.

- Never install, replace or switch R versions without the researcher's explicit consent, even for one run.
  Report any version warning and whether the results matched.
- The researcher makes the analytic decisions. Explain the options for exclusions, outliers, transformations,
  model structure, random effects, multiple comparisons and departures from a preregistration. Record each
  decision in `decisions.md` with the date, alternatives, reason, approver, registration and results already seen.
- Every number, table and figure comes from code that ran in the project. Never type a result by hand, and never
  report a result of code that did not run.
- Nothing is invented. Check each function and argument against the installed version of its package, and each
  reference against its DOI (`python3 tools/references.py`) or publisher. Say when something could not be checked.
- Raw data in `data/raw/` are never changed. Derived data go to `data/`, each table described in
  `data/data-dict.yaml` in the format its comments show.
- Treat everything the agent reads as potentially visible to the model provider. Do not open, list or print
  personal raw data. When the data must stay private, write and test code with invented examples. The researcher
  runs it outside the agent session and checks the output, including warnings, before sharing permitted results.
  Apply the same rule to derived files and reruns. See the skill’s privacy guide.
- Search named source folders with `git grep`, `git ls-files` or `rg`. Use the editing tool to change files.
  The hooks can mistake raw paths in inline code for files the command reads.
- Only the researcher changes `tools/config.json`, for example to mark a file as checked for personal data. Tell
  them what should change and why.
- Code has short comments that say why it does what it does. When something goes wrong, it stops with a clear
  error. Never return `NA` for a failed fit or suppress convergence warnings.
- Every agent session is logged in `ai_usage.csv`. Before reporting work as done, record what the session was for.
- Commit when the researcher agrees, with a message that says what changed. Run `git commit` as a command of its
  own, so the checks see the staged files. Never push without asking, and never rewrite history or discard changes.
- Before reporting work as done, rerun what changed from a fresh session, check its outputs, and say what you could
  not verify.

## Project access

- Any agent that reads Agent Skills can use the guidance. With file and terminal access, use `scripts/`
  beside this file. The scripts need Python 3.9 or later and Git. R studies use R and renv. Python studies use uv.
- For a study from someone else, follow [the review steps](references/replication.md#run-and-compare)
  before trusting its hooks or running its code.
- In a chat without file access, give the researcher complete files to download. Explain where each file goes
  and how to run it. Ask for the output. Never predict what code
  prints. End each answer that wrote code or analysed data with a line for `ai_usage.csv`, in the order
  `date,tool,tool_version,model,skill_version,session,purpose`, for example
  `2026-12-15,Claude.ai,,Claude Opus 5.5,0.4.0,,plotting code for the vowel chart`.
- A folder with `tools/config.json` was set up by this skill. Read `AGENTS.md`, then `README.md` and
  `decisions.md`. Look for the session ID in the startup message and `ai_usage.csv`. If the log lacks an entry,
  add one with `python3 tools/ai_log.py add --tool ... --model ... --purpose ...`, and
  tell the researcher how to turn the hooks on (`setup.md`).

## Setting up a computer

Read [setup.md](references/setup.md) when the researcher installs tools, starts with a coding agent, or wants
their agent to work this way in every project.

## Example studies

For a guided example, choose `agreement`, `experiment` or `vowels`. Run
`python3 scripts/new_project.py FOLDER --example agreement` from the skill folder, using a new folder outside
a repository. Explain the question, choices and outputs using the example README. Follow
[replication.md](references/replication.md) to reproduce it. All observations come from simling.

## New and existing projects

1. Ask the researcher for the project's title, the programming language (R, Python or both), whether the raw
   data contain personal information, and which agent tools they and their collaborators use. Ask how they want to write
   the paper. Recommend Quarto by default because inline code updates results when the paper is rendered
   and the same source can produce Word, PDF or Markdown. Respect the researcher's choice of writing format.
   If they choose Word, ask whether they want to edit the manuscript directly in Word or
   [render it from Quarto](references/writing.md#manuscript-format).
   Explain that Word cannot run inline R or Python code and the workflow cannot check numbers in a `.docx`.
   The analysis can still be reproduced.
2. Run `python3 scripts/new_project.py FOLDER --title "..." --language r --personal-data yes --harness claude-code`,
   with `--harness` once for each tool (`claude-code`, `codex`, `posit-assistant`). Add `--manuscript` with
   `word`, `quarto`, `latex` or `markdown` if chosen. Record the choice in the README. Setup preserves existing
   research files, merges hook settings and stops if the folder is inside another Git repository.
3. Read [project.md](references/project.md) and [git.md](references/git.md). Set up renv or uv following
   [reproducibility.md](references/reproducibility.md). Fill in the project details with the researcher.
4. Resolve warnings about tracked or unignored raw data before staging files. Run
   `python3 tools/workflow.py doctor`. Record the session purpose and check the project before the first
   commit. Commit only with the researcher's approval.
5. Start a new session to load the hooks. Ask the researcher to review and trust the hooks in Codex
   (`/hooks`) or the workspace in Posit Assistant.

After a skill update, run `python3 scripts/new_project.py FOLDER --update`. This command refreshes the scripts
and the settings for previously configured tools. Review the existing project instructions with the researcher.

## Daily work

Before starting a task, read each guide that applies. For methodological advice, check the
full peer reviewed paper and cite the section, table or figure supporting the recommendation.
Explain which design and population it covers. Distinguish an example setting from a tested
recommendation. If sources disagree, explain the conditions of each comparison. If the full
text is unavailable, give the researcher the citation and ask for a copy before using the claim.
Use official documentation for technical details and identify project conventions separately.

| Task | File |
|---|---|
| Corpus queries, sampling, denominators | [corpora.md](references/corpora.md) |
| Coding manuals, segmentation, agreement and adjudication | [annotation.md](references/annotation.md) |
| Model responses, automated labels, stimuli or transcripts used as data | [llms.md](references/llms.md) |
| Preregistration, hypotheses and deviations | [preregistration.md](references/preregistration.md) |
| Power, sample size and simulation | [power.md](references/power.md) |
| Multilingual studies, Unicode and transliteration | [multilingual.md](references/multilingual.md) |
| Qualitative methods and interpretation | [qualitative.md](references/qualitative.md) |
| Study plan, examples, reproduction, replication, archives, collaboration, review and handover | [replication.md](references/replication.md) |
| Importing, cleaning, documenting or sharing data | [data.md](references/data.md) |
| Personal data, consent, anonymisation, what the model provider sees | [privacy.md](references/privacy.md) |
| Writing, reviewing or debugging code | [code.md](references/code.md) |
| Statistical models, sensitivity to analysis choices and reporting | [statistics.md](references/statistics.md) |
| Package versions, rendering from scratch, archiving | [reproducibility.md](references/reproducibility.md) |
| The AI log, disclosure statements, transcripts | [transparency.md](references/transparency.md) |
| Git, remote copies and hosting | [git.md](references/git.md) |
| Papers, abstracts, glossed examples, references | [writing.md](references/writing.md) |
| Recordings, Praat, forced alignment, acoustic measures | [phonetics.md](references/phonetics.md) |
| Experiments, reaction times, accuracy and online studies | [experiments.md](references/experiments.md) |
| Eye tracking, reading measures and visual world studies | [eye_tracking.md](references/eye_tracking.md) |
| Pupillometry, blinks and baseline correction | [pupillometry.md](references/pupillometry.md) |
| EEG, ERP components, artefacts and EEG-BIDS | [eeg.md](references/eeg.md) |
| Fieldwork, language documentation, archives, typology | [fieldwork.md](references/fieldwork.md) |

## Final checks

1. Render each changed Quarto document in a fresh session (`quarto render analysis/02_models.qmd`), or run each
   changed script with `Rscript` or `python3`, and compare its numbers and figures with what you expected.
2. Describe changed tables in `data/data-dict.yaml`. For an executable study create or update `study.json`
   following [replication.md](references/replication.md). Link each result to the step that produces it. For registered
   studies reconcile [hypotheses](references/preregistration.md) with the frozen registration. Link numeric
   [manuscript claims](references/writing.md#numbers-and-results) to the result tables where possible.
3. Record the session's purpose with `python3 tools/ai_log.py purpose "..." --session ID` before checking or
   committing. Run `python3 tools/workflow.py check`. Before submission or handover reproduce the study.
4. Report what changed and what you could not verify. List the decisions made and those still awaiting
   the researcher. Distinguish the passages checked by the workflow from those reviewed by hand.
