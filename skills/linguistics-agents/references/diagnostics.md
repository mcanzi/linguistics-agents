# Model diagnostics

See also [convergence](convergence.md) and [reporting model results](statistics.md).

## Linear models

- Check whether the analysis accounts for [related observations](related_observations.md)
  (Knief & Forstmeier, 2021, p. 2588).
  Treating repeated measurements as independent can inflate the false positive rate
  (Knief & Forstmeier, 2021, Box 1).
- Plot residuals against fitted values to look for outliers and changes in spread
  (Knief & Forstmeier, 2021, p. 2585). When comparing two groups, a test assuming equal
  variances can give too many false positives when the smaller group has much more
  variable responses (Knief & Forstmeier, 2021, p. 2585).
- Inspect a normal quantile plot of the residuals (Knief & Forstmeier, 2021, Box 2).
  A formal normality test can miss departures in small samples and pick up small ones
  in large samples (Knief & Forstmeier, 2021, Box 2).
- When both predictor and outcome are skewed, check whether a very small p value
  depends on an observation that is extreme on both variables (Knief & Forstmeier, 2021, p. 2588).
  Studentised residuals measure discrepancy, hat values measure leverage and Cook's
  distance measures influence (Knief & Forstmeier, 2021, p. 2580).

### Weighing a departure

Knief and Forstmeier (2021, p. 2581 and Figure 1b) simulated 100 combinations of predictor
and outcome distributions. With 100 observations and a nominal 5% threshold, false positive
rates ranged from 3.7% to 5.8% (Knief & Forstmeier, 2021, p. 2581).
With ten observations, four combinations produced rates between 8.6% and 11%
(Knief & Forstmeier, 2021, p. 2581).
Even when a test performs well, a linear model for counts can predict negative values
(Knief & Forstmeier, 2021, p. 2587).

## Linear mixed models

Check the distributions of the residuals and the random effects (Schielzeth et al., 2020, p. 1142).
When little variance lies between groups, the estimated random intercepts can look nearly normal
even when the underlying distribution is skewed (Schielzeth et al., 2020, Figure 2).
Two peaks can indicate an omitted categorical predictor (Schielzeth et al., 2020, p. 1149).

- In simulations, most of the variance of an omitted higher level appeared in the random
  intercepts for groups nested within it (Schielzeth et al., 2020, Figure 3, D2).
  For an omitted crossed factor, almost all of its variance went into the residuals
  (Schielzeth et al., 2020, Figure 3, D4).
- When residual variance changed with a predictor, confidence intervals for fixed effects
  contained the true value less often than intended (Schielzeth et al., 2020, pp. 1144–1145).
  These simulations excluded [random slopes](mixed_models.md)
  (Schielzeth et al., 2020, p. 1150).

For a [posterior predictive check](bayesian.md#fitting-the-model), compare observations with
simulations on a feature relevant to the question, such as the frequency of extreme values
(Schielzeth et al., 2020, p. 1142).

## Count models

Check [overdispersion](counts.md#extra-variation-and-zeros) in Poisson models
(Knief & Forstmeier, 2021, p. 2588). Compare the observed number of zeros with what
the model predicts ([Too et al., 2025, §8.1](counts.md#sources)).

### R example

Here `fit` is a Poisson regression on many texts with a predictor called `formal` coded 0 or 1.
The [DHARMa vignette](#technical-references) describes the simulated residuals, which should
be uniform between 0 and 1 under the fitted model.

```r
simulated <- DHARMa::simulateResiduals(fit)
plot(simulated)
DHARMa::testDispersion(simulated)
DHARMa::testZeroInflation(simulated)
DHARMa::plotResiduals(simulated, form = model.frame(fit)$formal, rank = FALSE)
```

With `rank = FALSE`, the last plot retains the predictor's original values
(DHARMa help for `plotResiduals`).

## Worked example

Suppose a linear model gives these fitted vowel durations. Each residual is the observed
duration minus the fitted duration.

| Fitted duration | Observed durations | Residuals |
|---|---|---|
| 60 ms | 58, 60, 62 ms | −2, 0, 2 ms |
| 120 ms | 100, 120, 140 ms | −20, 0, 20 ms |

### Checks and reporting

Both sets of residuals have mean zero. The first spans 4 ms and the second spans 40 ms.
For a linear mixed model, report the checks of assumptions and explain changes to the model
([Meteyard & Davies, 2020, Table 7](statistics.md#sources)).

## Sources

- Schielzeth, H., Dingemanse, N. J., Nakagawa, S., Westneat, D. F., Allegue, H., Teplitsky, C., Réale, D.,
  Dochtermann, N. A., Garamszegi, L. Z., & Araya-Ajoy, Y. G. (2020). Robustness of linear mixed-effects models to
  violations of distributional assumptions. Methods in Ecology and Evolution, 11(9), 1141–1152.
  [doi:10.1111/2041-210X.13434](https://doi.org/10.1111/2041-210X.13434).
- Knief, U., & Forstmeier, W. (2021). Violating the normality assumption may be the lesser of two evils. Behavior
  Research Methods, 53(6), 2576–2590. [doi:10.3758/s13428-021-01587-5](https://doi.org/10.3758/s13428-021-01587-5).

## Technical references

- [DHARMa vignette](https://cran.r-project.org/web/packages/DHARMa/vignettes/DHARMa.html) on simulated residuals.
