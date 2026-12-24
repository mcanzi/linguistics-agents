# Effect sizes and uncertainty

A significance decision leaves out the size of the effect and the precision of the estimate
(Vasishth & Gelman, 2021, §2.1.2).

## Reporting an estimate

Compare estimates and their confidence intervals side by side (Vasishth & Gelman, 2021, §2.1.2).
In ten studies of agreement attraction, four estimates passed the authors’ significance threshold
(Vasishth & Gelman, 2021, Table 1). All ten were negative (Vasishth & Gelman, 2021, Figure 4).
For one study the estimated change in reading time was −75 ms, with a 95% confidence interval from
−133 to −16 ms (Vasishth & Gelman, 2021, §2.1.2). In a larger [replication](replication.md) the estimate
was −22 ms and the interval ran from −46 to 3 ms (Vasishth & Gelman, 2021, §2.1.2).

## Significant results from small studies

When [power](power.md) is low, selecting significant results tends to exaggerate the size of an effect
and can even give the wrong sign (Vasishth & Gelman, 2021, §1.2). In simulations with 40 participants,
16 items and a true difference of 120 ms, 89% of the significant estimates exceeded 120 ms
(Vasishth & Gelman, 2021, §4.4, Figure 8).

## Testing for equivalence

A nonsignificant difference can mean that the effect is small or that the estimate is too imprecise to
tell (Lakens et al., 2018, Example 1).

1. Specify and justify the smallest effect of interest before seeing the results (Lakens et al., 2018,
   Discussion). A quantitative prediction or a perceptual threshold can supply the bounds
   (Lakens et al., 2018, “Objective justification”).
2. Use raw units if the theory predicts a difference on that scale (Lakens et al., 2018, “Raw versus
   standardized equivalence bounds”). In the example by Lakens et al. (2018, same section),
   half a point equals half a standard deviation when the standard deviation is 1 and a whole
   standard deviation when it is 0.5.
3. For two one-sided tests at 5% each, conclude equivalence if the 90% confidence interval falls entirely
   inside the bounds (Lakens et al., 2018, Figure 2 and Examples 1 and 2). Equivalence allows a nonzero effect
   within those bounds (Lakens et al., 2018, Example 3).
4. For a separate two-sided test against zero at 5%, use the 95% interval (Lakens et al., 2018, Figure 2).
   A difference can pass both tests (Lakens et al., 2018, Example 3).

## Worked example

Suppose differences smaller than 15 ms in either direction are negligible. These constructed examples
use normal sampling distributions with known standard errors. Both estimates are 3 ms.

| Standard error | 90% interval | 95% interval | Conclusion |
|---|---|---|---|
| 4 ms | −3.6 to 9.6 ms | −4.8 to 10.8 ms | Equivalent within ±15 ms |
| 12 ms | −16.7 to 22.7 ms | −20.5 to 26.5 ms | Inconclusive |

### Checks and reporting

The intervals are 3 ms plus or minus 1.645 and 1.960 standard errors respectively.
Both 95% intervals include zero. Only the first 90% interval lies inside the equivalence bounds.

## Combining studies

A random-effects meta-analysis allows true effects to vary across studies (Vasishth & Gelman, 2021,
§2.1.3). Estimates with larger standard errors receive less weight (Vasishth & Gelman, 2021, §2.1.3).
Selective publication of significant results can bias the combined estimate upwards in magnitude
when power is low (Vasishth & Gelman, 2021, §§1.2 and 2.1.2).

## Sources

- Lakens, D., Scheel, A. M., & Isager, P. M. (2018). Equivalence testing for psychological research: A tutorial.
  Advances in Methods and Practices in Psychological Science, 1(2), 259–269.
  [doi:10.1177/2515245918770963](https://doi.org/10.1177/2515245918770963). Read as the
  [author manuscript](https://doi.org/10.31234/osf.io/v3zkt).
- Vasishth, S., & Gelman, A. (2021). How to embrace variation and accept uncertainty in linguistic and
  psycholinguistic data analysis. Linguistics, 59(5), 1311–1342.
  [doi:10.1515/ling-2019-0051](https://doi.org/10.1515/ling-2019-0051). Read as the
  [author manuscript](https://doi.org/10.31234/osf.io/zcf8s).
