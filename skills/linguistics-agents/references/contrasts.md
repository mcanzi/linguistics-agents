# Contrasts and interactions

Choose the comparison before seeing the condition means (Schad et al., 2020, Introduction).
See [contrast coding](contrast_coding.md) for R and [posterior summaries](posterior.md#describing-the-posterior)
for Bayesian estimates.

## From means to contrasts

A contrast is a weighted sum of condition means with weights that sum to zero (Schad et al., 2020,
“Centered contrasts”). For example, weights of −1, 0.5 and 0.5 compare the average of the last two
means with the first.

- In a linear model with an intercept and indicators for one factor, each indicator coefficient compares
  a level with the reference (Quené & van den Bergh, 2008, equation 4).
- With one coefficient per condition mean and no intercept, subtract the two coefficients of interest
  (Quené & van den Bergh, 2008, equation 5). A test of either coefficient alone compares that mean
  with zero (Schad et al., 2020, Table 5).
- When two indicators interact, the coefficient of the first gives its effect where the second is zero
  (Quené & van den Bergh, 2008, equation 11). The effect at that reference level can differ from the
  average effect over both levels (Brehm & Alday, 2022, pp. 3–6).

## Worked example

Suppose two groups read predictable and unpredictable words. Define the cost as the extra time for
unpredictable words. The numbers below are constructed means.

| Reading language | Predictable | Unpredictable | Cost |
|---|---:|---:|---:|
| First language | 500 ms | 540 ms | 40 ms |
| Second language | 600 ms | 670 ms | 70 ms |

The group difference is 100 ms for predictable words and 130 ms for unpredictable words.
Giving both word types equal weight yields a group difference of 115 ms.

Does the cost differ between groups? In a 2 × 2 design, test the difference between the two costs
with an interaction (Schad et al., 2020, “Interactions between contrasts”).
Here the estimate is 70 − 40 = 30 ms, or equivalently 130 − 100 = 30 ms.
Relative to each group's predictable words, the costs are 40 / 500 = 8% and 70 / 600 ≈ 11.7%.

If readers share items, account for both readers and items in the [mixed model](mixed_models.md)
(Quené & van den Bergh, 2008, “Crossed random effects”). Report the interaction estimate and its
standard error or confidence interval (Meteyard & Davies, 2020, Table 7).

## Larger designs

With three primes and three targets, the overall interaction has four degrees of freedom
(Schad et al., 2020, Table 25). A prediction that matching pairs are faster than mismatches takes
one degree of freedom (Schad et al., 2020, Table 25).

For an interaction contrast, make the weights sum to zero in each row and each column to exclude
the main effects (Schad et al., 2020, “A priori interaction contrasts”). In their example, the
three matching cells each get −2 and the six mismatches each get 1 (Schad et al., 2020, Figure 6
and following matrix). Dividing these weights by six gives the mean time for mismatches minus the
mean for matches.

## Sources

- [Schad et al. (2020)](contrast_coding.md#sources)
- [Quené & van den Bergh (2008)](glmm.md#sources)
- [Brehm & Alday (2022)](contrast_coding.md#sources)
- [Meteyard & Davies (2020)](statistics.md#sources)
