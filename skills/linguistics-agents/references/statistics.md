# Planning and reporting statistics

The researcher chooses the analysis. Explain the options and consequences, write the code, report the software's
results and warnings, and record decisions in `decisions.md`. For departures from a
preregistration, say which decisions followed inspection of the results
([Willroth & Atherton, 2024, “Timing of deviation”](preregistration.md#sources)).

See [mixed models](mixed_models.md) and [models for other outcomes](mixed_models.md#models-for-other-outcomes).
For observational data see [choosing predictors](choosing_predictors.md), for the size of a result
[effect sizes](effect_sizes.md) and for performance on new cases [prediction](prediction.md).

## Planning the model

For a linear mixed model, preregister the outcome, fixed effects and covariates, how to choose
random effects and how to select the model (Meteyard & Davies, 2020, p. 19).
Specify fixed effects from the hypotheses and random effects from the sampling units and design
(Meteyard & Davies, 2020, Table 7). For planned comparisons see
[contrasts](contrasts.md#from-means-to-contrasts) and [contrast coding](contrast_coding.md).

Examine distributions and [missing observations](missing_data.md) before the main analysis
([Huebner et al., 2020, Data screening](cleaning.md#sources)). In Methods, explain which
changes to the plan followed those checks and why (Huebner et al., 2020, Table 5, point 3).
Report each [departure from the plan](preregistration.md#checking-coverage) and its consequences
for interpretation (Willroth & Atherton, 2024, Table 1).

For [response times](response_times.md#scale-of-response-times), if you try several transformations,
avoid reporting only the one that produces a significant effect (Brysbaert & Stevens, 2018, p. 16,
recommendation 4).

### With project tools

Copy the [analysis plan](../assets/analysis_plan.md) into the project and fill it in with the researcher.

## Worked example

Which difference does a coefficient describe? Suppose mean response times are 500 ms for predictable words and 560 ms
for unpredictable words. Consider a linear model with an intercept and a single predictor fitted to these two means.

| Predictor values for predictable and unpredictable words | Intercept | Slope |
|---|---:|---:|
| 0 and 1 | 500 ms | 60 ms |
| −1 and 1 | 530 ms | 30 ms |

### Checks and reporting

Recover each mean by adding the intercept to the slope times the predictor value. The second slope is half as large
because the predictor spans two units. Both codings give a 60 ms difference.

## Power

For a repeated measures priming study, compare participant and item counts by
[simulation](power.md#simulation-design) (Brysbaert & Stevens, 2018, pp. 8–9).
In one simulation of a 16 ms effect, estimated power with 40 participants and 40 items was 41% on the
response time scale and 59% on the inverse scale (Brysbaert & Stevens, 2018, Tables 4–5).
The authors limit their sample size recommendations to designs where stimuli occur in all conditions
(Brysbaert & Stevens, 2018, p. 17).

## Reporting

Meteyard and Davies (2020, p. 13) sampled 400 articles, excluded 16 without a linear mixed model
and could not access one. They found 304 papers that gave no random effect estimates
(Meteyard & Davies, 2020, p. 14).

| What to report for a linear mixed model | Meteyard & Davies (2020) |
|---|---|
| Software and version | Table 7, Software |
| Planned power analysis, including assumed fixed effects and random effect variances | Table 7, Power analysis |
| Data cleaning, exclusions and transformations | Table 7, Assumptions |
| Checks of model assumptions from plots of [residuals](diagnostics.md) and random effects | §4.1.3 and Table 7 |
| Number of observations and counts of participants, items and other sampling units | Table 7, Selection of fixed and random effects |
| Models compared, order, criterion, rationale and comparison results | Table 7, Model comparison |
| Formulas of successful and failed fits and reasons for changes | Table 7, Convergence issues |
| Final model formula and measure of fit | Table 7, Model and Model output |
| Fixed effect estimates, standard errors or confidence intervals, test statistics and any p values | Table 7, Model output |
| Standard deviations or variances of random effects and any correlations or covariances fitted | Table 7, Model output |

Share the analysis code and, where possible, the data (Meteyard & Davies, 2020, Table 7, Data and code).
See [plots](plots.md) and [manuscript format](writing.md#manuscript-format).

## Sources

- [Huebner et al. (2020)](cleaning.md#sources) on decisions prompted by screening.
- [Willroth & Atherton (2024)](preregistration.md#sources) on reporting departures from a plan.
- Brysbaert, M., & Stevens, M. (2018). Power analysis and effect size in mixed effects models: A tutorial. Journal
  of Cognition, 1(1), 9. <https://doi.org/10.5334/joc.10>
- Meteyard, L., & Davies, R. A. I. (2020). Best practice guidance for linear mixed-effects models in psychological
  science. Journal of Memory and Language, 112, 104092. <https://doi.org/10.1016/j.jml.2020.104092>
