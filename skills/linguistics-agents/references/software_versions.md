# Software versions

Survey respondents reported different results with different software versions (Meteyard & Davies,
2020, pp. 10–12). Incompatible libraries can prevent a rerun (Trisovic et al., 2022, RQ 5).
Record program versions (Sandve et al., 2013, rule 1) and list project dependencies
(Wilson et al., 2017, 2g). The [study plan](study_plan.md) lists the version files, and
[rendering](rendering.md) covers caches and saved fits.

## Package versions

Report the software and versions used to fit the model (Meteyard & Davies, 2020, Table 7).
A lock file records the versions selected for the project.

### R packages with renv

Initialise the project once. After installing or updating packages, record the versions in the project
library. The [default snapshot](https://rstudio.github.io/renv/reference/snapshot.html)
uses detected dependencies. The setting `"all"` includes every package in the project library. Set it for the
project, since `renv::status()` reports packages recorded with `snapshot(type = "all")` alone as inconsistent.

```r
renv::init()
renv::install("lme4")
renv::settings$snapshot.type("all")
renv::snapshot()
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

On another computer, run [`uv sync --locked`](https://docs.astral.sh/uv/concepts/projects/sync/)
to install the recorded versions. Commit `pyproject.toml` and `uv.lock`,
never `.venv/`. `uv.lock` is not edited by hand. Astral's guide to
[working on projects](https://docs.astral.sh/uv/guides/projects/) describes these steps.

To see the versions in a uv environment, run [`uv pip list`](https://docs.astral.sh/uv/pip/inspection/).

## Other software

Input and output formats can change between versions ([Sandve et al., 2013, rule 3](reproducibility.md#sources)).
Record the versions of external programs such as Praat or ELAN in the study’s README
([Sandve et al., 2013, rule 3](reproducibility.md#sources)). For Praat, run `praat --version`.

## Session information

For this skill, end the analysis with `sessionInfo()` in R or the Python version and the package list.

## Sources

- [Meteyard & Davies (2020)](statistics.md#sources)
- [Sandve et al. (2013)](reproducibility.md#sources) on keeping the exact versions of all programs.
- [Trisovic et al. (2022)](code.md#sources) on rerunning shared code and recording versions.
- [Wilson et al. (2017)](project.md#sources) on stating what the code depends on.
