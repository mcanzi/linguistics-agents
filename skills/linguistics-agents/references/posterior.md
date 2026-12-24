# Posterior summaries

Divergences after warmup can bias posterior draws ([Bürkner, 2017, §4.6](bayesian.md#sources)).
Inspect the chains, R̂ and effective sample sizes ([Bürkner, 2017, §4.7](bayesian.md#sources)).
For a check on [model fit](bayesian.md#fitting-the-model), compare observations with simulated responses
from the posterior predictive distribution ([Bürkner, 2017, §3](bayesian.md#sources)).
See [planned contrasts](contrasts.md) and [effect sizes](effect_sizes.md).

## Describing the posterior

For a continuous parameter or [contrast](contrasts.md), Kruschke (2021, Table 1, step 3B) recommends
the mode with a highest density interval or the median with an equal-tailed interval.
Name both summaries and give the probability covered by the interval (Kruschke, 2021, Table 1, step 3B).
A 95% equal-tailed interval leaves 2.5% in each tail. For a smooth distribution with one peak, a 95%
highest density interval contains the densest values covering 95% of the probability.

Report a credible interval alongside the probability that a coefficient has a particular sign
([Winter & Bürkner, 2021, §3.8](counts.md#sources)). In their model, the posterior
probability of a lower gesture rate when speaking to a professor than when speaking to a friend
was .98 (Winter & Bürkner, 2021, §3.8).
The estimated change in log rate was −0.11 with a 95% credible interval of −0.23 to 0.00
at the reported precision (Winter & Bürkner, 2021, §3.6).

## Decisions

- Explain why the study needs a decision and which rule you use (Kruschke, 2021, Table 1, step 4A).
  A rule for a null value should allow a decision in its favour as well as against it
  (Kruschke, 2021, Table 1, step 4A).
- Set the bounds of negligible effects before seeing the results
  (Kruschke, 2021, “Reporting any decisions”). Justify these bounds and the required probability
  (Kruschke, 2021, Table 1, step 4C).
- Report the estimate and interval alongside the decision (Kruschke, 2021, Table 1, step 4E).
  Say whether the decision changes under other priors (Kruschke, 2021, Table 1, step 5E).

## Worked example

Suppose a researcher defines a duration difference between −5 and +5 ms as negligible for a particular task. Consider
100 illustrative posterior draws for stressed minus unstressed duration. Four fall below −5 ms, six between −5 and 0
ms, 65 between 0 and 5 ms and 25 above 5 ms. None falls on a boundary.

| Question | Draws counted | Estimated probability |
|---|---|---:|
| Is the difference positive? | 65 + 25 | .90 |
| Is the difference negligible by the chosen definition? | 6 + 65 | .71 |
| Does the increase exceed 5 ms? | 25 | .25 |

### Checks and reporting

The first two rows overlap. The 65 small positive differences contribute to both.
The second row estimates the probability of a negligible effect using all 100 draws.
Another decision rule compares the limits of a credible interval with the bounds of negligible effects
(Kruschke, 2021, “Reporting any decisions”).

## Sources

- [Bürkner (2017)](bayesian.md#sources) on checks before interpretation.
- [Kruschke (2021)](bayesian.md#sources) on intervals, decisions and reporting.
- [Winter & Bürkner (2021)](counts.md#sources) on posterior probabilities and intervals.
