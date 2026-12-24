# Intraclass correlation

An intraclass correlation coefficient (ICC) measures the reliability of repeated numerical measurements
across raters, sessions or trials by the same rater (Koo & Li, 2016, Table 2). The population ICC is
the share of variance attributable to differences between cases, with the denominator depending on
what counts as error (Liljequist et al., 2019, §§2.4.2–2.4.3).

Pearson’s correlation can be high even when one rater systematically gives higher scores
([Klie et al., 2024, §3.3.3](annotation.md#sources)). For example, the scores 1, 2, 3 and 3, 4, 5
have a correlation of 1, yet the raters differ by two points on every case.

## Choosing the form

| Design or aim | Form | Source |
|---|---|---|
| A different set of randomly sampled raters for each case | One-way random effects | Koo & Li, 2016, pp. 156–157 |
| The same randomly sampled raters for all cases, with conclusions about similar raters | Two-way random effects | Koo & Li, 2016, p. 157 |
| The same raters for all cases, with conclusions about these raters only | Two-way mixed effects | Koo & Li, 2016, p. 157 |
| The study uses one rating per case | Single measurement, even when several raters took part in the reliability study | Koo & Li, 2016, pp. 157–158 |
| The study uses the mean of k ratings | Mean of k measurements | Koo & Li, 2016, p. 157 |
| The same scores are needed | Absolute agreement | Koo & Li, 2016, p. 158 |
| A constant shift between raters is acceptable | Consistency in a two-way model | Liljequist et al., 2019, §2.4.3 |

For a given definition and number of ratings, the two-way random and mixed models give the same
estimate (Koo & Li, 2016, p. 158). For repeated sessions or repeated measurements by one rater,
Koo and Li (2016, Figure 1) recommend a two-way mixed model with absolute agreement.

## Systematic differences

For single measurements in a complete table of cases by raters or sessions, Liljequist et al.
(2019, §5.2) suggest comparing the one-way estimate with both two-way estimates.
A substantially higher consistency estimate than absolute agreement suggests a systematic shift
(Liljequist et al., 2019, §2.4.5). In the presence of such shifts, omit the one-way estimate and
report both two-way estimates with confidence intervals (Liljequist et al., 2019, §7).

If each rater always measures at the same point in a sequence, differences between raters can include
effects of practice or fatigue (Liljequist et al., 2019, §2.6, example 1).

## Worked example

In this constructed example the second rater scores all six cases higher than the first.
The function implements the two-way formulas for single measurements from a complete table
(Liljequist et al., 2019, equations 12 and 14).

```r
icc <- function(x) {
  x <- as.matrix(x)
  n <- nrow(x)
  k <- ncol(x)
  fitted <- outer(rowMeans(x), colMeans(x), "+") - mean(x)
  cases <- k * var(rowMeans(x))
  raters <- n * var(colMeans(x))
  error <- sum((x - fitted)^2) / ((n - 1) * (k - 1))
  c(
    consistency = (cases - error) / (cases + (k - 1) * error),
    agreement = (cases - error) / (cases + (k - 1) * error + k / n * (raters - error))
  )
}
ratings <- data.frame(first = c(10, 12, 15, 18, 20, 24), second = c(13, 16, 18, 20, 24, 27))
round(icc(ratings), 2)
round(icc(ratings[2:4, ]), 2)
```

### Checks and reporting

Consistency is .99 and absolute agreement .84. Restricting the calculation to cases 2 to 4
gives .92 and .55, even though their ratings have stayed the same.

## Interpreting the value

- An ICC can be low when the cases are very similar (Koo & Li, 2016, p. 158).
  In the one-way model without systematic shifts, a population ICC of .80 means the standard
  deviation of measurement error is half the standard deviation of the true scores
  (Liljequist et al., 2019, §2.7).
- Decide how much error the intended use permits (Liljequist et al., 2019, §2.7).
  Consider the range covered by the confidence interval (Koo & Li, 2016, Figure 3).
  In a simulation with three measurements per case, an estimate of .80 gave approximate 95%
  limits of .55 and .94 for 10 cases and .74 and .85 for 100 (Liljequist et al., 2019, §4.1, Figure 8).

## Reporting

Specify the model, single or mean measurement, agreement or consistency, software, estimate and
95% confidence interval (Koo & Li, 2016, p. 160). For labels and categories, use the coefficients in
[agreement](agreement.md). For scores built from items or trials, see [reliability](reliability.md).

## Sources

- [Klie et al. (2024)](annotation.md#sources) on correlation and agreement.
- Koo, T. K., & Li, M. Y. (2016). A guideline of selecting and reporting intraclass correlation coefficients for
  reliability research. Journal of Chiropractic Medicine, 15(2), 155–163.
  [doi:10.1016/j.jcm.2016.02.012](https://doi.org/10.1016/j.jcm.2016.02.012).
- Liljequist, D., Elfving, B., & Skavberg Roaldsen, K. (2019). Intraclass correlation: A discussion and demonstration of
  basic features. PLOS ONE, 14(7), e0219854.
  [doi:10.1371/journal.pone.0219854](https://doi.org/10.1371/journal.pone.0219854).
