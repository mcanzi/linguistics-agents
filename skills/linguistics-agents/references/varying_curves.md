# Curves that vary between groups

In a [generalised additive mixed model](gamms.md), a random intercept lets speakers differ
in level ([Coretta & Casillas, 2025, §3.4](gamms.md#sources)).
A separate smooth for each speaker also allows differences in shape
([Coretta & Casillas, 2025, §4](gamms.md#sources)).

## Average curve and smoothness

Include an average curve if you want to estimate the general trend or predict for new groups
(Pedersen et al., 2019, pp. 20–21). In a simulation with an average curve, omitting it
lowered AIC from 1554 to 1550 (Pedersen et al., 2019, Table 1B).
Interpreting the average as a population curve assumes random sampling of groups and
additive deviations from the average (Pedersen et al., 2019, note 11).

Here `group` is an unordered factor (Pedersen et al., 2019, note 1).

| Curves | Smoothing penalty across groups | Terms | Pedersen et al. (2019) |
|---|---|---|---|
| Common shape, different levels | One curve | `s(x) + s(group, bs = "re")` | G, p. 11 |
| Average and deviations | Shared | `s(x, m = 2) + s(x, group, bs = "fs", m = 1)` | GS, pp. 15 and 35 |
| Average and deviations | Separate | `s(x, m = 2) + s(x, by = group, m = 1) + s(group, bs = "re")` | GI, p. 17 |
| Separate curves | Shared | `s(x, group, bs = "fs")` | S, p. 19 |
| Separate curves | Separate | `group + s(x, by = group)` | I, p. 19 |

- Group smooths can reproduce the average trend, leaving the estimated average too flat
  (Pedersen et al., 2019, p. 35). For thin plate splines, penalising first derivatives
  for groups and second derivatives for the average can help (Pedersen et al., 2019, p. 35).
- With few observations per group, estimating separate penalties may be difficult
  (Pedersen et al., 2019, p. 30). A shared penalty can smooth away rapid changes in noisy
  data or overfit slowly changing curves in less noisy data (Pedersen et al., 2019, Figure 18).
  Compare S and I by AIC or [prediction on new data](prediction.md) if you suspect such
  differences (Pedersen et al., 2019, pp. 29–30).
- Pedersen et al. (2019, p. 10) recommend ML or REML in `gam()`.
  For large data sets, `bam()` can reduce memory use (Pedersen et al., 2019, p. 33).

## Conditions within groups

When each speaker contributes contours in both conditions, allow the reference curve and
the difference between conditions to vary by speaker ([Sóskuthy, 2021, §4, recommendation 2](gamms.md#sources)).
In simulations of second formant contours with cubic regression splines and `k = 5`,
the shape test detected 57.4% of true differences with this model and 5.7% with a separate
smooth for each speaker and condition combination (Sóskuthy, 2021, §3.3, Table 3).
For a comparison between speakers, omit the random difference smooth (Sóskuthy, 2021, §1.2.3).

The example uses the [ordered condition factor](gamms.md#choosing-the-terms) and two random
smooths (Sóskuthy, 2021, §§1.2.3 and 3.3).
Here each `series` identifies one recording with 15 equally spaced measurements numbered 1 to 15.

```r
measurements$series <- factor(measurements$series)
measurements <- measurements[order(measurements$series, measurements$time), ]
with(measurements, stopifnot(
  nrow(measurements) > 0, !anyNA(series), is.numeric(time),
  all(table(series) == 15), all(time == rep(1:15, length.out = length(time)))
))
measurements$first <- !duplicated(measurements$series)
measurements$speaker <- factor(measurements$speaker)
measurements$condition <- as.ordered(measurements$condition)
contrasts(measurements$condition) <- "contr.treatment"

fit <- mgcv::bam(
  value ~ condition + s(time) + s(time, by = condition) +
    s(time, speaker, bs = "fs", xt = "cr", k = 5) +
    s(time, speaker, by = condition, bs = "fs", xt = "cr", k = 5),
  data = measurements, discrete = TRUE, na.action = na.fail
)
```

Here `gam.side()` in mgcv 1.9-5 warns because several smooths use time.

## Series of measurements

For remaining dependence within contours, Sóskuthy (2021, §4, p. 25) considers an AR(1)
error model. In [`bam()`](https://rdrr.io/cran/mgcv/man/bam.html), `rho` applies to consecutive
rows and `AR.start` marks independent series, so a gap in time still counts as one step.

This extension averages the residual autocorrelation at lag one across recordings from the
fit without AR(1) (Sóskuthy, 2021, §§1.2.2 and 2.2).

```r
errors <- split(residuals(fit), measurements$series)
rho1 <- mean(vapply(errors, \(x) acf(x, lag.max = 1, plot = FALSE)$acf[2], numeric(1)))
fit <- update(fit, rho = rho1, AR.start = first)
```

For nonzero `rho`, [`bam()`](https://rdrr.io/cran/mgcv/man/bam.html) returns standardised
residuals in `fit$std.rsd` for this Gaussian model with identity link.

## Sources

- Pedersen, E. J., Miller, D. L., Simpson, G. L., & Ross, N. (2019). Hierarchical generalized additive models in
  ecology: An introduction with mgcv. PeerJ, 7, e6876. [doi:10.7717/peerj.6876](https://doi.org/10.7717/peerj.6876)
- [Sóskuthy (2021) and Coretta & Casillas (2025)](gamms.md#sources).
