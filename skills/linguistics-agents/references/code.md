# Writing code

Write the analysis so that a colleague in the field can follow it and the researcher can explain every line.

## Readable code

- Each script or document starts with a short comment, or a paragraph in Quarto, that says what it does, what it
  reads and what it writes.
- Use short comments for the reason behind an exclusion, the source of a formula or a link to `decisions.md`.
- Choose descriptive names such as `tokens_stressed`, `fit_duration` and `normalise_lobanov()`.
- Keep the style the project already uses, such as the tidyverse or base R, and pandas or polars.
- When two scripts need the same code, put it in a function in `R/` or `src/` and call it from both.

## Error handling

- Stop with a clear error if a calculation fails. Returning `NA`, a default or an empty table can make a
  failed calculation look like a result.
- Report convergence and singularity warnings to the researcher ([statistics.md](statistics.md)).
- Use a second method after a failure only if the researcher requested it. Identify the method that ran.
- Validate files, downloads and settings when reading them. For example, check a required column with
  `stopifnot("f1_hz" %in% names(tokens))`.

## Package interfaces

Check each function and argument against the installed package version. In R use `?lmer` and
`packageVersion("lme4")`. In Python use `help()` and `importlib.metadata.version("pandas")`.
The same call can behave differently across versions.

## Checking results

- Each data step prints what it did ([data.md](data.md)).
- Test each calculation in `R/` or `src/` against an example worked out by hand. Include normalisation,
  coding schemes and exclusion rules. Use testthat in R, or unittest or pytest in Python.
- Find and fix the cause of each failed check or test. Never change the expected value to match the output, and never
  remove or loosen a check to make it pass. Tell the researcher when a check fails and why.

## Scope

Limit changes to the task. Ask the researcher before renaming, restyling or restructuring working code.
Before writing a helper, search the project for one that does the same job.

## Figures

Generate figures at the journal's requested width. Specify size and resolution, for example with
`ggsave("figures/vowel_space.png", width = 180, height = 120, units = "mm", dpi = 300)`. Axis labels give the
measure and its unit.

## Sources

- Wickham, H. The tidyverse style guide: syntax (comments) and functions (comments).
  <https://style.tidyverse.org/syntax.html#comments>
- Wilson, G., Bryan, J., Cranston, K., Kitzes, J., Nederbragt, L., & Teal, T. K. (2017). Good enough practices in
  scientific computing. *PLOS Computational Biology*, 13(6), e1005510. <https://doi.org/10.1371/journal.pcbi.1005510>
