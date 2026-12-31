# linguistics-agents 1.2.1

* Archive checks recognise equivalent Unicode spellings of raw folder names. Checks for personal
  columns consider both comma and semicolon separators in ambiguous CSV headers.
* Search checks verify that Git ignores the raw folder. The hooks check common paths built in
  inline R code and recursive directory listings.
* Setup prepares updates before changing managed files and saves settings last. Session logging
  keeps agents with the same session ID separate and preserves files in abandoned lock folders.
* Reference checks omit URL queries and fragments. Manuscript checks reject shifted columns and
  distinguish counts from escaped percentages.
* Reproduction checks inline R and Python steps for lockfiles, handles rounding at a tolerance
  boundary and distinguishes decimal values that round to the same number in R.

# linguistics-agents 1.2.0

* Hermes Agent can run the same project checks and log sessions. The researcher enables a profile
  plugin and chooses the trusted study folders. Personal data stay outside Hermes sessions.
* Setup supports Pi. The researcher can approve access to personal data for one session with a local
  model from any provider. Raw files stay read-only. Commit checks and archive exclusions still apply.
* Pi asks again on resuming a private conversation and ends access on model changes. The hooks also
  check common writes in inline R and Python code.
* The checks recognise Windows path separators and trailing slashes when comparing study folders.
  They also catch copies of personal raw files when an archive excludes only unrelated folders.
* Both editions explain when a local agent may work with personal data.

# linguistics-agents 1.0.1

* The checks of shell commands recognise more commands that change raw data or read personal data. They follow
  variables, loops, subshells, command substitution and scripts passed to `bash -c` or `eval`, and cover PowerShell,
  `apply_patch` input and copies of the raw folder made with `tar`, `zip`, `cp` or `rsync`. They refuse fewer harmless
  commands, such as searches limited to a depth above the raw folder.
* The hooks also check the search and code tools of Posit Assistant. A damaged session log no longer blocks the
  tool call that repairs it.
* A command with a long text, such as the description of an issue, is no longer refused as a path.
* A lock on the session log that a stopped program left behind is removed after a minute.
* The search for names before anonymous review reads aliases, emails, ORCID iDs and affiliations in `CITATION.cff` and
  the groups of GitLab addresses, and finds accented names in file names from Macs.
* Table headers in another encoding than UTF-8 give an error that says so. Commits of projects with submodules
  are checked, and so are files that replace links.
* Requirements with spaces around `==` count as pinned versions. Large bibliographies are read faster.
* The scripts read letters such as `ä` when a desktop program starts R without a language setting.
* Setup leaves no empty folder behind when it refuses a destination, and says when an existing `CLAUDE.md` keeps
  Claude Code from reading `AGENTS.md`.
* The guides correct the instructions for recording all packages with renv, for restarting `glmer()` fits, for the
  versions of Praat in Parselmouth and for the random slopes of the ordinal example.
* The guides have new advice on regression with automatic codes, few groups, the pitch methods of Praat and
  missing outcomes.

# linguistics-agents 1.0.0

* The agreement example, guidance build and inventory now use R. Only the tests contain Python scripts.
* Reproduction uses the temporary study’s renv library and lockfile and ignores inherited uv project paths.
* The Windows hook recognises a command continued across lines, including a split Git option.
* The guides are organised by type of data, coding and analysis. Each covers one topic, stays short
  and links to related guides, so an agent loads only what the current step needs.
* The guides on single fields of linguistics are gone. What they said about data and
  analysis moved to the guides on ratings, transcripts, corpora, participants and feature tables.
* New guides cover tidy tables, spreadsheets, plots, choosing and correlated predictors, prediction,
  random forests, multivariate data, reliability, intraclass correlation, effect sizes, counts,
  ordinal models, contrast coding, related observations, related languages, cleaning data, replication
  and frequency, single trial and continuous EEG analyses.
* New guides on language data cover corpus design, dispersion, association, text measures, word vectors,
  automatic coding, forced alignment, movement and the timing of turns.
* The skill lists what to settle before a new analysis, including the unit of a row, the origin of the
  values, the outcome, the comparison and earlier decisions.
* New templates help with an analysis plan, an annotation manual and the review of a manuscript.
* Hooks also refuse `git checkout FILE`, `git switch --discard-changes`, and `find` commands that change or delete raw
  data. Options of programs such as `sudo`, `env` and `xargs` no longer hide the program that runs, and options
  on a continued line are read too.
* `ai_log add --date` accepts only dates written as YYYY-MM-DD.
* Setup stops before changing files or permissions if an existing `tools/config.json` lacks a nonempty
  `skill_version`.
* Each project script starts with a comment that says what it does.

# linguistics-agents 0.6.0

* Raw data stay out of archives and staged file checks flag them even when the path differs
  in letter case. Concurrent sessions take turns updating the log. A null byte stops a text file
  from being read as a shorter file.
* The guides link project setup to code review, data checks to analysis decisions and
  archiving to the version of the study being shared.
* Project setup, hooks and checks now use R 4.2 or later for every study. See the
  [requirements](README.md#requirements) and [update instructions](README.md#updating-a-project).
* CSV results can specify an absolute tolerance for each named column. The experiment example
  allows small differences in model estimates and requires exact counts.
* Setup preserves unrelated hooks. Searches with Grep and Glob must start outside folders
  that contain personal raw data.
* The inventory checks section links, guide coverage and the generated guidance edition.

# linguistics-agents 0.5.2

* Six new guides cover acceptability judgements, syntax and semantics experiments, language acquisition,
  bilingualism, sociolinguistics and conversation analysis. They cite 31 papers. The existing guides
  link to them where the topics meet.
* A linked manuscript passage has to contain the whole number. A table value of 50 no longer matches
  `N = 50 000` or `N = 50 %`, and 500 no longer matches `1 500`. Nonbreaking and thin spaces count as spaces.
* The Python and R scripts read the same table cells as numbers. Cells such as `5_0` or digits of other scripts
  are text, also when results are compared within a tolerance. One test suite covers both versions.
* Hooks recognise the raw data and `tools/` when a path is typed in other letter case. On most Macs
  `DATA/RAW` opens `data/raw`, and the Python hook allowed such paths.
* `ai_log add` requires a tool and a model. Updating a project replaces only the hooks that setup wrote and
  keeps your own hooks that mention `tools/hook.py`.

# linguistics-agents 0.5.1

* The guide index groups topics by research stage and method. The eye tracking guide adds reading
  measures and EyeLink Data Viewer fields.
* Typology has its own guide. Separate guides cover reproducing an analysis, replicating a study
  with new observations and archiving the files.
* Six statistical guides cover model diagnostics, contrasts and interactions, generalised linear
  mixed models, Bayesian inference, generalised additive mixed models and missing data.
* The guides link methods to study design and statistical decisions. Examples from methods papers
  cover power, text normalisation, interview translation and the effect of task design on model labels.

# linguistics-agents 0.5.0

* New guides cover eye tracking, pupillometry and EEG, including ERPs. The guides include worked
  examples of analysis decisions and separate research papers from technical documentation.
* The revised guides cite 16 additional methods papers and link recommendations to specific
  sections, figures and tables.

# linguistics-agents 0.4.0

* The plugin and skill are now called `linguistics-agents`, so they differ from the guidance edition
  `linguistics-research`. Install with `claude plugin install linguistics-agents@linguistics-agents`.
* New icons, without a logo in the README: a photo of a mountain at dusk for the plugin and of the sun
  setting over a city for the guidance edition.
* Hooks allow a new raw file to be imported with `mv -n` and checksums to be calculated with
  `workflow.py check --fingerprint`, also beside other commands. A refused import or checksum names the
  command the hook allows, and a refusal says when the command runs outside the project. Literal commit
  messages and session purposes can mention raw paths. Quoted heredocs, also several in one command, can
  contain apostrophes and are checked as text, except commit messages.
* Commands that name the raw data without reading them pass the hooks: text written with `echo`, `printf`
  or a quoted heredoc to `cat`, folders made with `mkdir`, files made read-only with `chmod`, `git check-ignore`,
  simple `grep` patterns, file existence tests and exclusions for `grep` and `rsync`. The hook checks the
  program and argument positions. Pipes and redirections can change which arguments qualify.
* The hook blocks malformed shell calls and missing or broken project settings before tool use. The Claude
  Code settings also request blocking if that hook fails. The privacy guide describes how to work with
  invented examples and review output outside the agent session.
* Hooks refuse recursive searches and listings (`grep -r`, `ls -R`, `find`, `tree`, `rg --no-ignore`)
  from a folder that holds personal raw data, and they expand wildcards and braces before checking a path.
* The rules ask agents to run `git commit` as a command of its own, to search with `git grep`, `git ls-files`
  or `rg`, and to change files with the editing tool, so that the hooks need not stop them.
* Shell checks read `#` as text, so neither a comment nor a `#` inside a word hides the rest of the line,
  and shell keywords such as `then`, `do` and `{` no longer hide the program that follows them. An import
  or checksum needs plain words in its own command only.
* Tool calls log a session whose hooks started during it, such as the session that ran setup, so the
  agent no longer adds a second row for it.

* Added a guidance edition for researchers who want the methods guides without installing project tools.
  It leaves out the setup guide, install steps, agent instruction files and settings paths, which the plugin
  directory refuses. Git identity moved from the setup guide to the Git guide.
* Setup now stops before adopting unrelated tools or changing the permissions of hard linked raw files.
  The session log uses an atomic replacement and respects read only files. Hooks check paths through
  symbolic links and stop a commit when table inspection fails.
* The privacy check now flags Excel files and other recognised binary tables for researcher review.
* Corrected the data dictionary, Git recovery steps, package and cache instructions, and guidance on
  mixed models, vowel normalisation and experiment timing.
* Local teaching examples now warn about a different R version and continue with the selected R.
  Research projects and CI still require the recorded version.
* Added automatic checks that rebuild the experiment and vowels archives with R, Quarto and Praat on GitHub Actions.
* Setup now stops before writing through symbolic links or changing permissions in a linked raw data folder.
* The workflow now checks study files outside the raw data folder even when Git ignores them.
* Renamed the ToBI example from `corpus` to `agreement`.
* Recommended Quarto as the default manuscript format for new projects. Researchers can also choose Word,
  LaTeX or Markdown. New READMEs explain how to check results in the chosen format.
* Moved the three examples into the standard project folders and added a reproducible figure to each.
  The simulated inputs are read only and stay outside Git. Example archives include the original CSVs.
* Compared each rebuilt result at its declared step and checked that later steps leave it intact.
* Checked registered hypotheses against result IDs and dated decisions. Added checks of linked manuscript
  passages against saved and rebuilt CSV tables.
* Compared the reaction time estimates with and without training trials and added agent review scenarios.
* Fixed cleanup of temporary renv libraries on Python 3.9 so it leaves linked package permissions intact.
* Pinned renv in both R examples and reused the installed copy when its version matches.
* Moved the software requirements into the skill instructions for compatibility with the Codex validator.
* Added `references.py`, which compares the title and year of each reference with the record of its DOI at doi.org.
* Added `workflow.py archive --anonymous`, which finds names, email addresses and paths that identify the authors
  before anonymous review.
* Noted a project without a Git remote in `workflow.py doctor`.
* Described projects without GitHub: Git on its own, other hosts and direct uploads to Zenodo.
* Added `workflow.py preview` to inspect a study from a trusted copy of the skill without running its code.
* Preserved Windows paths in shell checks and used forward slashes for data dictionary messages.
* Moved the Python 3.9 job to Ubuntu 24.04, limited test permissions and pinned the actions and CI tools.
* Added project diagnostics, input checksums, independent reruns and local archive review.
* Added three worked simling studies with reference outputs.
* Added workflows for research decisions, model outputs as data, multilingual and qualitative research,
  corpus analysis, annotation, power, preregistration and independent review.
* Checked staged data, documented columns and package pins. Project updates reuse hook settings.
* Reported malformed transcript entries and missing package locks in study plans.
* Preserved unrelated hooks during updates and rejected invalid settings before changing a project.
* Checked existing data when a staged dictionary changes. Streamed staged tables and retained only their headers for inspection.
* Protected existing log entries from blank purposes and invalid CSV records.
* Stopped project setup when Git reports a repository error, including a bare repository without a working tree.
