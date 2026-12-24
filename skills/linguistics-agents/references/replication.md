# Replication

A replication tests a published claim on new observations. Rerunning the original data and code is a
[reproduction](reproducibility.md), and other choices on the same data are a
[sensitivity analysis](analysis_choices.md#sensitivity-to-analysis-choices).

## Planning

- Decide which populations of speakers and items the replication should cover
  ([Winter & Grice, 2021, §4](related_observations.md#sources)).
  An effect specific to the original items can disappear with a new sample of items
  (Winter & Grice, 2021, §1).
- Set and justify the [smallest effect of interest](effect_sizes.md) before seeing the results
  ([Lakens et al., 2018, Discussion](effect_sizes.md#sources)).
- A significant estimate from a study with low power can lead to overly optimistic estimates of
  [power](power.md) for the replication (Vasishth & Gelman, 2021, §1.2).
  Given a suitable meta-analysis, simulate power at its mean estimate and at both interval limits
  (Vasishth & Gelman, 2021, §3).
- Vary the numbers of [participants and items](power.md#participants-and-items) in the simulation
  (Vasishth & Gelman, 2021, Appendix A.3).
- [Preregister](preregistration.md) the hypotheses, methods and criteria for interpreting the results
  ([Willroth & Atherton, 2024, introduction](preregistration.md#sources)).
  For an equivalence test include the bounds (Lakens et al., 2018, Discussion).

## Comparing the results

Compare the estimates and their intervals (Vasishth & Gelman, 2021, §2.1.2).
Effects can vary across studies even when power is high (Vasishth & Gelman, 2021, §1.2).
Vasishth and Gelman (2021, §2.1.4, Figure 6) compare a model’s predicted range with a 95%
credible interval for the effect, distinguishing partial overlap from an interval that lies
entirely within the prediction.
For a joint estimate, see [combining studies](effect_sizes.md#combining-studies).

## Sources

- [Winter & Grice (2021)](related_observations.md#sources) on sampling items.
- [Willroth & Atherton (2024)](preregistration.md#sources) on recording the plan.
- [Vasishth & Gelman (2021)](effect_sizes.md#sources) on power, exaggerated estimates and replications.
- [Lakens et al. (2018)](effect_sizes.md#sources) on choosing equivalence bounds.
