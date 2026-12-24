# Rendering documents

A project render can reuse previous results (Quarto, “Managing execution”, Freeze).
See also [software versions](software_versions.md).

## Rendering from scratch

Run `quarto render analysis/02_models.qmd --cache-refresh` from the project folder. Rendering one document bypasses
project freezing. Refreshing the cache also reruns cached computations that might otherwise reuse results after the
data change. See Quarto, “Managing execution”, Cache and Freeze.

## Reporting numerical results

Generating numbers from the analysis can prevent copying errors (Laurinavichyute et al., 2022, p. 26).
In Quarto, inline code inserts a computed value into a sentence. For other writing formats, follow the
[manuscript guidance](writing.md#manuscript-format).

```markdown
Vowels were longer in stressed syllables (`r estimate_ms` ms, 95% CI [`r lower_ms`, `r upper_ms`]).
```

In Python documents the inline form is `` `{python} estimate_ms` ``.

## Random numbers

Record the seed to repeat a sequence of random draws (Sandve et al., 2013, rule 6). In this skill each document that
draws random numbers (simulations, bootstraps, random samples of tokens, MCMC chains) sets a seed once at the top. Use
`set.seed(2026)` in R, `rng = numpy.random.default_rng(2026)` in Python, and `seed = 2026` in `brms::brm()`.

## Long computations

For example, `saveRDS(fit, "output/models/fit.rds")` saves a fitted R model. Refreshing the Quarto cache
does not update a file that a script only reads.

With the following setting in `_quarto.yml`, project renders reuse results in `_freeze/` when the document source is
unchanged.

```yaml
execute:
  freeze: auto
```

A change to an input file can leave the document source unchanged. Render each affected document as described
[above](#rendering-from-scratch). See also [testing in a fresh directory](reproducibility.md#review-and-handover).

## Sources

- [Laurinavichyute et al. (2022)](reproducibility.md#sources) on inserting numbers by code.
- [Sandve et al. (2013)](reproducibility.md#sources) on seeds and saved results.

## Technical references

- Posit. Inline code (Quarto). <https://quarto.org/docs/computations/inline-code.html>
- Posit. Managing execution (Quarto). <https://quarto.org/docs/projects/code-execution.html>
