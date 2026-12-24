# Generalised additive mixed models

A smooth fits a curve to the data with a penalty for excessive variation
(Coretta & Casillas, 2025, §1.1). Consider a smooth when the shape of the predicted
difference is unclear (Sóskuthy, 2021, §1.1). For linear effects see [mixed models](mixed_models.md).

## Choosing the terms

For two conditions, Sóskuthy (2021, §1.2.4 and Figure 5) splits the difference into a shift in
level and a change in shape. In mgcv the fixed terms are
`value ~ condition + s(time) + s(time, by = condition)` with an ordered factor and treatment
contrasts (Sóskuthy, 2021, p. 9 and note 1).
The first smooth describes the reference condition and the second estimates the change in shape
([mgcv, factor smooths](https://rdrr.io/cran/mgcv/man/factor.smooth.html)).

When the conditions vary within speakers, allow the difference to vary by speaker as well
([random smooths](varying_curves.md#conditions-within-groups), Sóskuthy, 2021, §4, recommendation 2).
For [series of measurements](varying_curves.md#series-of-measurements), Sóskuthy (2021, §4, p. 25)
also considers autoregressive errors within each series.

### Additional smooths

| Term | Meaning | Documentation |
|---|---|---|
| `te(x, z)` | A joint smooth with separate penalties for the two directions | [Tensor products](https://rdrr.io/cran/mgcv/man/te.html) |
| `s(x) + s(z) + ti(x, z)` | Separate smooths and their interaction | [Smooth terms](#technical-references) |
| `s(x, y)` | A surface with the same smoothing in all directions by default | [Smooth terms](#technical-references) |
| `s(latitude, longitude, bs = "sos")` | A surface on a sphere with coordinates in degrees | [Spherical splines](https://rdrr.io/cran/mgcv/man/smooth.construct.sos.smooth.spec.html) |
| `s(hour, bs = "cc")` | A cyclic curve joining 0 and 24 if the fit specifies `knots = list(hour = c(0, 24))` | [Cyclic splines](https://rdrr.io/cran/mgcv/man/smooth.construct.cr.smooth.spec.html) |

The [mgcv families](https://rdrr.io/cran/mgcv/man/family.mgcv.html) include `binomial` for
[binary responses](glmm.md), `nb` for [negative binomial counts](counts.md) and `ocat` for
[ordered responses](ordinal_models.md).

## Testing a difference

- For a prediction about level, test the condition coefficient (Sóskuthy, 2021, §1.2.4).
  For a prediction about shape, test the difference smooth (Sóskuthy, 2021, §1.2.4 and §4, note 6).
- For any difference, compare the model with one that omits both difference terms, keeping the
  reference smooth and random effects (Sóskuthy, 2021, §1.2.4).
  For a likelihood ratio test of different fixed effects, fit both models by maximum likelihood
  (`method = "ML"`, Sóskuthy, 2021, §4, recommendation 3). In mgcv 1.9-5, `bam()` then warns and ignores
  `discrete = TRUE` (`?mgcv::bam`, argument `method`).
- Another option for any difference is to test level and shape each at half the chosen significance
  level (Sóskuthy, 2021, §3.4.1). When speakers were assigned at random to two groups in the F2 data,
  the false positive rate was 11.4% for two tests at .05 and 6.4% for two tests at .025
  (Sóskuthy, 2021, §§3.2 and 3.4, Table 4).
- For a difference at a predicted time, inspect the interval around the difference curve
  (Sóskuthy, 2021, §1.2.4 and Figure 6). The two curves can differ even when their
  own intervals overlap (Sóskuthy, 2021, §1.2.4).
  Searching the plot for any point where the interval excludes zero gives an unreliable test of
  an overall difference (Sóskuthy, 2021, §3.4.2 and Figure 8).

## Checks and reporting

- Check [residuals](diagnostics.md) with a quantile plot and inspect their autocorrelation
  (Sóskuthy, 2021, §4, p. 26).
- If the estimated degrees of freedom approach the upper limit `k'` in
  [`k.check()`](https://rdrr.io/cran/mgcv/man/k.check.html), try a larger basis dimension `k`
  (Sóskuthy, 2021, §4, p. 25). Choosing `k` from the diagnostic p value alone missed variation
  in pitch curves (Sóskuthy, 2021, §3.1.2).
- Plot predictions to see the shape and size of a smooth (Coretta & Casillas, 2025, §§3.3–3.4).
- Flag p values close to the threshold because the tests are approximate (Sóskuthy, 2021, §4,
  recommendation 5).

See also [pitch](pitch.md#comparing-contours), [pupil size](pupillometry.md#testing-the-prediction)
and [gaze](visual_world.md#choosing-a-time-course-analysis).

## Sources

- Coretta, S., & Casillas, J. V. (2025). A tutorial on generalised additive mixed effects models for bilingualism
  research. Linguistic Approaches to Bilingualism, 15(4), 429–452.
  [doi:10.1075/lab.23076.cor](https://doi.org/10.1075/lab.23076.cor)
- Sóskuthy, M. (2021). Evaluating generalised additive mixed modelling strategies for dynamic speech analysis. Journal
  of Phonetics, 84, 101017. [doi:10.1016/j.wocn.2020.101017](https://doi.org/10.1016/j.wocn.2020.101017). Read as the
  accepted manuscript.

## Technical references

- Wood, S. mgcv: smooth terms (`?smooth.terms`) and large data sets (`?bam`).
  <https://rdrr.io/cran/mgcv/man/smooth.terms.html>
