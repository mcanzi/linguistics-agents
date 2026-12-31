---
name: linguistics-agents
description: Help linguists set up, document and reproduce research projects. Use for studies, datasets, corpora, experiments, recordings, annotations, statistical analyses and papers, including projects with ai_usage.csv or tools/config.json. Guides software setup, Git, privacy, AI disclosure, data dictionaries, analysis decisions and archiving. Covers trials, ratings, corpus counts, transcripts, speech, eye tracking, EEG, interviews, multilingual text and model outputs, with coding and annotator agreement, mixed models, power, preregistration and replication.
license: MIT
metadata:
  version: "1.2.1"
  repository: https://github.com/mcanzi/linguistics-agents
---

# Linguistics research with a coding agent

The researcher is responsible for the study. Help others with access to the data reproduce the results and see
who made each decision, which tools they used and what they checked. Explain unfamiliar commands the first time
you use them. Before installing software or changing many files, explain what the command will do.

## Rules

`new_project.R` copies these rules into `AGENTS.md` for new projects. They also apply to existing projects.

- Never install, replace or switch R versions without the researcher's explicit consent, even for one run.
  Report any version warning and whether the results matched.
- The researcher makes the analytic decisions. Explain the options for exclusions, outliers, transformations,
  model structure, random effects, multiple comparisons and departures from a preregistration. Record each
  decision in `decisions.md` with the date, alternatives, reason, approver, registration and results already seen.
- Every number, table and figure comes from code that ran in the project. Never type a result by hand, and never
  report a result of code that did not run.
- Nothing is invented. Check each function and argument against the installed version of its package, and each
  reference against its DOI (`Rscript --vanilla tools/run.R references`) or publisher. Say when something could not be
  checked.
- Raw data in `data/raw/` are never changed. Derived data go to `data/`, each table described in
  `data/data-dict.yaml` in the format its comments show.
- Keep personal data out of the session unless the Pi project extension confirms researcher approval for
  local analysis in this session. Only then may you list and read the files needed for the task.
  Otherwise test code with invented examples. The researcher runs it privately and reviews all output,
  including warnings. Apply the same rule to derived files and reruns. See the skill’s personal data guide.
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

- Any agent that reads Agent Skills can use the guidance. With file and terminal access, use `scripts/` beside this
  file. The scripts need Git and R with the packages listed in [setup.md](references/setup.md). R studies use R and
  renv. Python studies use uv.
- For a study from someone else, follow [the review steps](references/reproducibility.md#run-and-compare)
  before trusting its hooks or running its code.
- In a chat without file access, give the researcher complete files to download. Explain where each file goes
  and how to run it. Ask for the output. Never predict what code
  prints. End each answer that wrote code or analysed data with a line for `ai_usage.csv`, in the order
  `date,tool,tool_version,model,skill_version,session,purpose`, for example
  `2026-12-15,Claude.ai,,MODEL,SKILL_VERSION,,plotting code for the vowel chart`. Replace `MODEL` with your
  model and `SKILL_VERSION` with the version at the top of this file. Leave a field empty if you do not know it.
- For an existing project, check for `skill_version` in `tools/config.json` before treating it as a project
  set up by this skill. Read `AGENTS.md`, then `README.md` and
  `decisions.md`. Look for the session ID in the startup message and `ai_usage.csv`. If the log lacks an entry,
  add one with `Rscript --vanilla tools/run.R ai_log add --tool ... --model ... --purpose ...`, and
  tell the researcher how to turn the hooks on (`setup.md`).

## Setting up a computer

Read [setup.md](references/setup.md) when the researcher installs tools, starts with a coding agent, or wants
their agent to work this way in every project.

## Example studies

For a guided example, choose `agreement`, `experiment` or `vowels`. Run
`Rscript --vanilla scripts/run.R new_project FOLDER --example agreement` from the skill folder, using a new folder
outside a repository. Explain the question, choices and outputs using the example README. Follow
[the reproduction steps](references/reproducibility.md#run-and-compare). All observations come from simling.

## New and existing projects

1. Ask the researcher for the project's title, the programming language (R, Python or both), whether the raw
   data contain personal information, and which agent tools they and their collaborators use. Ask how they want to write
   the paper. Recommend Quarto by default because inline code updates results when the paper is rendered
   and the same source can produce Word, PDF or Markdown. Respect the researcher's choice of writing format.
   If they choose Word, ask whether they want to edit the manuscript directly in Word or
   [render it from Quarto](references/writing.md#manuscript-format).
   Explain that Word cannot run inline R or Python code and the workflow cannot check numbers in a `.docx`.
   The analysis can still be reproduced.
2. Run
   `Rscript --vanilla scripts/run.R new_project FOLDER --title "..." --language r --personal-data yes --harness claude-code`,
   with `--harness` once for each tool (`claude-code`, `codex`, `hermes`, `pi`, `posit-assistant`). Add `--manuscript` with `word`,
   `quarto`, `latex` or `markdown` if chosen. Record the choice in the README. Setup preserves existing research
   files, merges hook settings and stops if the folder is inside another Git repository.
3. Read [project.md](references/project.md) and [git.md](references/git.md). Set up renv or uv following
   [the package instructions](references/software_versions.md#package-versions). Fill in the project details with the
   researcher.
4. Resolve warnings about tracked or unignored raw data before staging files. Run
   `Rscript --vanilla tools/run.R workflow doctor`. Record the session purpose and check the project before the first
   commit. Commit only with the researcher's approval.
5. Follow [the activation steps](references/setup.md#project-checks) and check a new session.
   Only the researcher enables the [Hermes plugin](assets/hooks/linguistics-agents/README.md) and lists trusted folders.
   For [local analysis](references/personal_data.md), check the Pi startup message.

After a skill update, run `Rscript --vanilla scripts/run.R new_project FOLDER --update`. This command refreshes the
scripts and the settings for previously configured tools. Review the existing project instructions with the
researcher.

## Daily work

Each guide covers one topic. Read only the guides the current step needs, and follow their links when another topic
comes up. Studies and numbers in the guides are examples from one design. Apply the reasoning to the researcher's
own data and never assume that the example describes them. If no guide covers the data or the method, say so, use the
general guides on data, coding and statistics, and look for a methodological paper with the researcher.

Take methodological advice, including reporting instructions, from peer reviewed methods papers that you have read in
full. Prefer journal papers to conference papers. Check each claim against the passage and cite its section, table or
figure. Omit advice that no paper supports. If the full text is unavailable, give the researcher the citation and ask
for a copy before using the claim.

Explain which design and population a source covers, and distinguish an example setting from a tested recommendation.
If sources disagree, explain the conditions of each comparison. Use official documentation for technical details.
Label project conventions and constructed examples, and keep definitions and arithmetic separate from empirical
findings.

### Before a new analysis

Settle these points before proposing a model or writing code. Look first in the data dictionary, the study plan,
the recorded decisions and the existing code. Ask the researcher about the rest, one question at a time, and offer the
answer you think most likely. For personal data start with the column definitions.

1. What is one row, and which rows share a speaker, item, text, recording or language?
2. Where do the values come from: an instrument, a participant's response, a human coder or a program?
3. What kind of outcome is it?
4. What is compared, and does it vary within or between speakers and items?
5. What is registered or decided already, and which results has the researcher seen?

Sum up the answers in two or three sentences and let the researcher correct them. Then choose the guides by the
data, how they were coded and the outcome. A small change to an existing analysis follows its plan and needs only the
points it affects.

### Research stages

| Stage | Guides |
|---|---|
| Planning | [project layout](references/project.md), [preregistration](references/preregistration.md), [power](references/power.md), [replication](references/replication.md), [corpus design](references/corpus_design.md) |
| Personal data | [definitions and consent](references/privacy.md), [handling](references/personal_data.md) |
| Statistics | [planning and reporting](references/statistics.md), [analysis choices](references/analysis_choices.md), [plots](references/plots.md) |
| Code and history | [writing code](references/code.md), [Git](references/git.md), [remote copies](references/git_remotes.md) |
| Reproduction | [run, compare and hand over](references/reproducibility.md), [study plan](references/study_plan.md), [software versions](references/software_versions.md), [rendering](references/rendering.md) |
| Writing | [papers](references/writing.md), [glossed examples](references/glossing.md), [AI use](references/transparency.md) |
| Publication | [archiving](references/archiving.md), [data citation](references/data_citation.md) |

### Data

| Data | Guides |
|---|---|
| Any table | [files and checks](references/data.md), [tidy layout](references/tidy_tables.md), [cleaning](references/cleaning.md), [data dictionary](references/data_dictionary.md), [spreadsheets](references/spreadsheets.md), [participants](references/participants.md) |
| Experiments | [design and exclusions](references/experiments.md), [software and timing](references/experiment_software.md), [response times and accuracy](references/response_times.md) |
| Ratings, tests and questionnaires | [ratings](references/ratings.md), [reliability](references/reliability.md) |
| Reading and gaze | [gaze recording](references/eye_tracking.md), [reading studies](references/reading_studies.md), [reading measures](references/reading_measures.md), [EyeLink exports](references/data_viewer.md), [visual world](references/visual_world.md) |
| Pupil size | [design and tests](references/pupillometry.md), [preprocessing](references/pupil_preprocessing.md) |
| EEG | [recording and processing](references/eeg.md), [ERP analysis](references/erp_analysis.md), [frequency, single trial and continuous analyses](references/eeg_continuous.md) |
| Speech | [recordings and measurements](references/phonetics.md), [TextGrids](references/textgrids.md), [forced alignment](references/forced_alignment.md), [pitch](references/pitch.md), [vowel formants](references/vowels.md) |
| Gesture and sign | [movement](references/movement.md) |
| Transcripts | [ELAN, CHAT and FLEx files](references/transcripts.md), [timing of turns](references/turn_timing.md) |
| Corpora | [corpus design](references/corpus_design.md), [queries, rates and variants](references/corpora.md), [dispersion](references/dispersion.md), [association](references/association.md) |
| Meaning and content of texts | [measures of text content](references/text_measures.md), [word vectors](references/word_vectors.md) |
| Several languages or scripts | [Unicode and tokenisation](references/multilingual.md), [feature tables](references/crosslinguistic_data.md) |
| Interviews and focus groups | [qualitative research](references/qualitative.md) |
| Output of a language model | [collecting and storing responses](references/llms.md), [evaluation](references/llm_evaluation.md) |

### Coding

| Task | Guides |
|---|---|
| Coding by people | [manuals, passes and adjudication](references/annotation.md), [agreement coefficients](references/agreement.md), [intraclass correlation](references/intraclass_correlation.md) |
| Coding by a program | [automatic coding](references/automatic_coding.md), [language models](references/llm_evaluation.md) |

### Analysis

| Outcome | Guide |
|---|---|
| A measurement such as duration | [mixed models](references/mixed_models.md) |
| Response time | [scale of response times](references/response_times.md#scale-of-response-times) |
| Yes or no, correct or wrong, one of two variants | [generalised linear mixed models](references/glmm.md) |
| A count, or a rate from samples of different sizes | [counts](references/counts.md) |
| One of three or more unordered categories | [models for other outcomes](references/mixed_models.md#models-for-other-outcomes) |
| Ordered categories | [ordinal models](references/ordinal_models.md) |
| A proportion or bounded scale | [models for other outcomes](references/mixed_models.md#models-for-other-outcomes) |

| Question | Guides |
|---|---|
| Which rows are related, and how does the model represent it? | [related observations](references/related_observations.md), [related languages](references/related_languages.md) |
| Which comparisons test the prediction? | [contrasts and interactions](references/contrasts.md), [contrast coding](references/contrast_coding.md) |
| Which control variables belong in the model? | [choosing predictors](references/choosing_predictors.md) |
| What if predictors are correlated with each other? | [correlated predictors](references/collinearity.md) |
| How can many variables be summarised, or cases grouped? | [multivariate data](references/multivariate.md) |
| Why does the model warn, and does it fit the data? | [convergence](references/convergence.md), [diagnostics](references/diagnostics.md) |
| Does the outcome change in a curve along time, age, frequency, location or another numeric predictor? | [generalised additive mixed models](references/gamms.md), [curves that vary between groups](references/varying_curves.md) |
| Which of many predictors help to predict the outcome, and does a simple model miss something? | [random forests](references/random_forests.md) |
| How well does a model predict new cases? | [prediction](references/prediction.md) |
| How large is an effect, and is it large enough? | [effect sizes](references/effect_sizes.md) |
| How could missing responses affect the estimate? | [missing data](references/missing_data.md) |
| How are Bayesian models fitted and reported? | [Bayesian models](references/bayesian.md), [posterior summaries](references/posterior.md) |

## Final checks

1. Render each changed Quarto document in a fresh session (`quarto render analysis/02_models.qmd`), or run each
   changed script with `Rscript` or `python3`, and compare its numbers and figures with what you expected.
2. Describe changed tables in `data/data-dict.yaml`. For an executable study create or update `study.json` following
   the [study plan](references/study_plan.md#study-inputs-and-outputs). Link each result to the step that produces it.
   For registered studies reconcile [hypotheses](references/preregistration.md) with the frozen registration. Link
   numeric [manuscript claims](references/writing.md#numbers-and-results) to the result tables where possible.
3. Record the session's purpose with `Rscript --vanilla tools/run.R ai_log purpose "..." --session ID` before checking
   or committing. Run `Rscript --vanilla tools/run.R workflow check`. Before submission or handover reproduce the
   study.
4. Report what changed and what you could not verify. List the decisions made and those still awaiting
   the researcher. Distinguish the passages checked by the workflow from those reviewed by hand.
