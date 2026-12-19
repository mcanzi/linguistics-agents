# Reproducibility

A project is reproducible when someone else, or the researcher in five years, can get every number, table and
figure again from the raw data and the code. Reproducing them needs the same package versions, code that runs from
start to end without manual steps, and an archived copy of both. Package updates can change the results of the same
model. Meteyard and Davies (2020) describe this problem for lme4.

## Package versions

Record the package versions of the project in a lock file and commit it with the code, so that another computer
can restore the same versions. Check that the lock file includes every package the analysis uses, including those
loaded indirectly. The README names the version of R or Python that the analysis ran with.
The commands in this guide are examples for the researcher to run.

### R packages with renv

Initialise the project once. After installing or updating packages, record the versions in the project
library. The default snapshot can omit packages that renv cannot detect in the code.

```r
renv::init()
renv::install("lme4")
renv::snapshot(type = "all")
renv::status()
```

On another computer, use `renv::restore()` to install the recorded versions.

`renv.lock` records the R version, the repositories and the versions of the packages in the snapshot. Commit
`renv.lock`, `.Rprofile`, `renv/settings.json` and `renv/activate.R`. renv keeps the library itself out of Git with
its own `.gitignore`. renv does not install R itself, and `rig` can install several versions side by side. The
[introduction to renv](https://rstudio.github.io/renv/articles/renv.html) by Ushey and Wickham describes these steps.

### Python packages with uv

If an existing project lacks package metadata, create `pyproject.toml` and use uv to add the packages.

```toml
[project]
name = "vowel-study"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = []
```

```sh
uv add pandas praat-parselmouth
```

On another computer, run `uv sync --locked` to install the recorded versions. Commit `pyproject.toml` and `uv.lock`,
never `.venv/`. `uv.lock` is not edited by hand. Astral's guide to
[working on projects](https://docs.astral.sh/uv/guides/projects/) describes these steps.

## Other software

Praat, the Montreal Forced Aligner, ELAN, PsychoPy and similar tools change their results between versions. The
README lists each one with its version, and each script that calls one prints the version it used (for Praat,
`praat --version`).

## Random numbers

Every document that draws random numbers (simulations, bootstraps, random samples of tokens, MCMC chains) sets a
seed once at the top. Use `set.seed(2026)` in R, `rng = numpy.random.default_rng(2026)` in Python, and `seed = 2026` in
`brms::brm()`.

## Rendering from scratch

Run `quarto render analysis/02_models.qmd --cache-refresh` from the project folder. Rendering one
document bypasses project freezing. Refreshing the cache also reruns cached computations that might
otherwise reuse results after the data change. Check the output against the current inputs.

## Reporting numerical results

In Quarto, use inline code for numerical results. For other writing formats, follow the
[manuscript guidance](writing.md#manuscript-format).

```markdown
Vowels were longer in stressed syllables (`r estimate_ms` ms, 95% CI [`r lower_ms`, `r upper_ms`]).
```

In Python documents the inline form is `` `{python} estimate_ms` ``.

## Long computations

Save slow model fits with `saveRDS()` in `output/models/` and read them back, but refit whenever their code or data
change, and refit everything before submission.

With the following setting in `_quarto.yml`, project renders reuse results in `_freeze/` when the
document source is unchanged.

```yaml
execute:
  freeze: auto
```

A change to an input file can leave the document source unchanged. Render each affected document
as described [above](#rendering-from-scratch). For a clean rebuild, use a fresh copy without
`_freeze/`, document caches or saved fits, and run all steps in order.

## Session information

The last chunk of each analysis document prints `sessionInfo()` in R, or the Python version and the locked
packages. The rendered output then shows what ran.

## Checking a project

Before submission or handover, follow [replication.md](replication.md). Report mismatches and unverified results.

### With project tools

Review the inputs, steps and expected results in `study.json` and run `python3 tools/workflow.py reproduce`.

## Archiving

The researcher can archive the code and derived data in a repository that assigns a DOI. Both options work without GitHub.

For a manual upload, the researcher [reviews a copy of the archive](replication.md#archive-and-review)
and uploads it to [Zenodo](https://zenodo.org) under New upload, to the OSF or to a linguistics repository
from [data.md](data.md). Zenodo accounts use ORCID, GitHub
or an email address. A record holds up to 100 files and 50 GB, and its DOI is registered when it is published.

The second route archives releases. Zenodo archives each new release of a connected GitHub or GitLab repository
and gives it a DOI. For a GitHub repository, the researcher takes these steps.

1. Sign in at <https://zenodo.org> with GitHub and authorise Zenodo.
2. On Zenodo's GitHub page, switch the repository on. It has to be public and have a licence.
3. Make a GitHub release. Zenodo archives it and gives it a DOI, and a new DOI for each later release.

Recordings and documentation data go to the archives in [data.md](data.md) and [fieldwork.md](fieldwork.md).

At submission, write a `CITATION.cff` in the project root. GitHub shows it on the repository
page and Zenodo uses it for the archived release. The DOI goes under `identifiers`. Leave out `repository-code`
when the code is not online. Code is often licensed under MIT
and data under CC BY 4.0, but the consent forms, the data's sources and the researcher's institution decide.

## Sources

- Meteyard, L., & Davies, R. A. I. (2020). Best practice guidance for linear mixed-effects models in psychological
  science. Journal of Memory and Language, 112, 104092. <https://doi.org/10.1016/j.jml.2020.104092>
- Wilson, G., Bryan, J., Cranston, K., Kitzes, J., Nederbragt, L., & Teal, T. K. (2017). Good enough practices in
  scientific computing. PLOS Computational Biology, 13(6), e1005510. <https://doi.org/10.1371/journal.pcbi.1005510>

## Technical references

- Posit. Managing execution (Quarto). <https://quarto.org/docs/projects/code-execution.html>
- Citation File Format. <https://citation-file-format.github.io/>
- Zenodo help. Creating a new upload. <https://help.zenodo.org/docs/deposit/create-new-upload/>
- Zenodo help. Creating an account. <https://help.zenodo.org/docs/get-started/create-an-account/>
- Zenodo help. Managing your quota. <https://help.zenodo.org/docs/deposit/manage-quota/>
- Zenodo help. Enabling a repository. <https://help.zenodo.org/docs/vcs/enable-repository/>
- GitHub Docs. Referencing and citing content.
  <https://docs.github.com/en/repositories/archiving-a-github-repository/referencing-and-citing-content>
