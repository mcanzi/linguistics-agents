# Reproducibility

A project is reproducible when someone else, or the researcher in five years, can get every number, table and
figure again from the raw data and the code. Reproducing them needs the same package versions, code that runs from
start to end without manual steps, and an archived copy of both. Package updates can change the results of the same
model. Meteyard and Davies (2020) describe this problem for lme4.

## R packages with renv

Initialise the library once. After installing or updating packages, record their versions and check the library.

```r
renv::init()
renv::install("lme4")
renv::snapshot()
renv::status()
```

On another computer, use `renv::restore()` to install the recorded versions.

`renv.lock` records the R version, the repositories and the version of every package. Commit `renv.lock`,
`.Rprofile`, `renv/settings.json` and `renv/activate.R`. renv keeps the library itself out of Git with its own
`.gitignore`. renv does not install R itself, so the README names the R version, and `rig` can install several
versions side by side.

## Python packages with uv

A project made by `new_project.py` already has its folders, so write a `pyproject.toml` by hand and let uv add the
packages.

```toml
[project]
name = "vowel-study"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = []
```

```sh
uv add pandas praat-parselmouth
uv run python src/measure_formants.py
```

On another computer, run `uv sync --locked` to install the recorded versions. Commit `pyproject.toml` and `uv.lock`,
never `.venv/`. `uv.lock` is not edited by hand.

## Other software

Praat, the Montreal Forced Aligner, ELAN, PsychoPy and similar tools change their results between versions. The
README lists each one with its version, and each script that calls one prints the version it used (`praat --version`,
`conda list montreal-forced-aligner`).

## Random numbers

Every document that draws random numbers (simulations, bootstraps, random samples of tokens, MCMC chains) sets a
seed once at the top. Use `set.seed(2026)` in R, `rng = numpy.random.default_rng(2026)` in Python, and `seed = 2026` in
`brms::brm()`.

## Rendering from scratch

Objects left in an R or Python session are not part of the analysis. A document counts as working only after
`quarto render analysis/02_models.qmd`, which runs it in a new session. Posit Assistant
and other tools that run code in the researcher's console leave objects behind that the document may depend on
without anyone noticing.

## Numbers in the text

Use inline code for numerical results in a Quarto document or paper.

```markdown
Vowels were longer in stressed syllables (`r estimate_ms` ms, 95% CI [`r lower_ms`, `r upper_ms`]).
```

In Python documents the inline form is `` `{python} estimate_ms` ``.

## Long computations

Save slow model fits with `saveRDS()` in `output/models/` and read them back, but refit whenever their code or data
change, and refit everything before submission.

Quarto's `freeze` keeps the results of earlier renders. With `execute: freeze: auto` in `_quarto.yml`, a project render
reruns a document only when its source changes, and the results are kept in `_freeze/`, which is committed. Freeze does
not detect changes to the data. After the data change, delete `_freeze/` and render again. Rendering a single document
(`quarto render analysis/02_models.qmd`) always runs its code.

## Session information

The last chunk of each analysis document prints `sessionInfo()` in R, or the Python version and the locked
packages. The rendered output then shows what ran.

## Checking a project

Before submission or handover, follow [replication.md](replication.md). Review the inputs, steps and expected
results in `study.json` and run `python3 tools/workflow.py reproduce`. Report mismatches and unverified results.

## Archiving

Keep the code and the derived data in a repository that gives a DOI. Neither of the two routes needs GitHub.

The first route uploads the project archive. Create it with `python3 tools/workflow.py archive --output study.zip`,
review it as [replication.md](replication.md#archive-and-review) says, and upload it at <https://zenodo.org> under
New upload, at the OSF or at a linguistics repository from [data.md](data.md). Zenodo accounts use ORCID, GitHub
or an email address. A record holds up to 100 files and 50 GB, and its DOI is registered when it is published.

The second route archives releases. Zenodo archives each new release of a connected GitHub or GitLab repository
and gives it a DOI. For a GitHub repository, follow these steps.

1. Sign in at <https://zenodo.org> with GitHub and authorise Zenodo.
2. On Zenodo's GitHub page, switch the repository on. It has to be public and have a licence.
3. Make a GitHub release. Zenodo archives it and gives it a DOI, and a new DOI for each later release.

Recordings and documentation data go to the archives in [data.md](data.md) and [fieldwork.md](fieldwork.md).

At submission, copy `assets/CITATION.cff` into the project root and fill it in. GitHub shows it on the repository
page and Zenodo uses it for the archived release. The DOI goes under `identifiers`. Leave out `repository-code`
when the code is not online. Code is often licensed under MIT
and data under CC BY 4.0, but the consent forms, the data's sources and the researcher's institution decide.

## Sources

- Meteyard, L., & Davies, R. A. I. (2020). Best practice guidance for linear mixed-effects models in psychological
  science. *Journal of Memory and Language*, 112, 104092. <https://doi.org/10.1016/j.jml.2020.104092>
- Ushey, K., & Wickham, H. Introduction to renv. <https://rstudio.github.io/renv/articles/renv.html>
- Astral. Working on projects (uv). <https://docs.astral.sh/uv/guides/projects/>
- Posit. Managing execution (Quarto). <https://quarto.org/docs/projects/code-execution.html>
- Citation File Format. <https://citation-file-format.github.io/>
- Zenodo help. Creating a new upload. <https://help.zenodo.org/docs/deposit/create-new-upload/>
- Zenodo help. Creating an account. <https://help.zenodo.org/docs/get-started/create-an-account/>
- Zenodo help. Managing your quota. <https://help.zenodo.org/docs/deposit/manage-quota/>
- Zenodo help. Enabling a repository. <https://help.zenodo.org/docs/vcs/enable-repository/>
- GitHub Docs. Referencing and citing content.
  <https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content>
- Wilson, G., Bryan, J., Cranston, K., Kitzes, J., Nederbragt, L., & Teal, T. K. (2017). Good enough practices in
  scientific computing. *PLOS Computational Biology*, 13(6), e1005510. <https://doi.org/10.1371/journal.pcbi.1005510>
