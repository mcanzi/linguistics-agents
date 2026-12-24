# Analysis choices

Record the researcher's decisions in `decisions.md`. See [preregistration](preregistration.md)
for the plan and the record of changes.

## Researcher degrees of freedom

Choices about what to measure, which observations to exclude and which predictors to include
can change the result (Roettger, 2019, §§3.1–3.4).

Coretta et al. (2023, p. 18) asked 46 teams to use the same recordings to test whether
speakers signal unusual word combinations acoustically. Of the 33 teams included in the
meta-analysis, 13 reported at least one effect that met their own criterion for statistical
reliability (Coretta et al., 2023, pp. 14–16).

Five teams measured fundamental frequency (f0) on the noun and treated typicality as a
categorical predictor (Coretta et al., 2023, p. 20). Their estimates after standardisation
ranged from −0.35 to 0.19 standard deviations (Coretta et al., 2023, pp. 12 and 20).
The teams differed both in how they summarised f0, for example by its mean or maximum,
and in which predictors and random effects they included (Coretta et al., 2023, p. 20).

Before collecting data, explain how the chosen measure relates to the hypothesis and
what size of effect the hypothesis predicts (Coretta et al., 2023, p. 22).

## Multiple tests

Roettger (2019, §4) simulated 10,000 data sets with 64 speakers and no effect of stress or accent.
At a threshold of .05, testing three uncorrelated outcomes for stress gave at least one false
positive in 14.6% of the simulations (Roettger, 2019, §4).
Testing each outcome without accent, with accent and with a stress by accent interaction raised
that rate to 31.5% when either a stress effect or its interaction counted (Roettger, 2019, Figure 3).
With correlations of .5 among outcomes, the rate was 28% (Roettger, 2019, p. 12).

If any one of several measures can support a claim, adjust for multiple tests even when the
measures correlate (Roettger, 2019, §5.1). See the [reading example](reading_studies.md#multiple-measures).

For a confirmatory experiment, specify the measures, inclusion criteria and analysis before
collecting data (Roettger, 2019, §5.3). For a corpus already collected, register the analysis
and how you will interpret the evidence before analysing it (Roettger, 2019, §5.3).
Distinguish exploratory findings from tests of predictions and test new hypotheses on new data
(Roettger, 2019, §5.2).

## Sensitivity to analysis choices

For secondary data, van den Akker et al. (2021, Q24) ask which sensitivity analyses, if any, are planned.
Even one uncertain exclusion rule can warrant comparing results with and without the excluded
observations (Steegen et al., 2016, pp. 703 and 709). If you fitted models with and without
a covariate, report both analyses and discuss the results (Roettger, 2019, §5.4).
For a change to the registered plan, report when it happened and which results were known then
(Willroth & Atherton, 2024, “Timing of deviation”). Show the original and revised results together
where possible (Willroth & Atherton, 2024, text following Table 1).

### With project tools

The [reaction time example](../assets/examples/experiment/README.md) fits the same model with and without
the training participant and checks both reported changes against one table.

## Multiverse analysis

A data multiverse compares the same analysis across data sets constructed from the same raw
observations (Steegen et al., 2016, pp. 703–704). A model multiverse varies assumptions such as
the error distribution or the set of predictors (Steegen et al., 2016, p. 710).

1. List defensible alternatives at each processing step, including coding and exclusions
   (Steegen et al., 2016, Table 1). Keep a step fixed when one option is clearly preferable
   (Steegen et al., 2016, p. 709).
2. Combine the options and remove incompatible combinations (Steegen et al., 2016, p. 706).
   Run the analysis on each remaining data set (Steegen et al., 2016, p. 707).
3. Show the result for each combination so readers can see which decisions change it
   (Steegen et al., 2016, Figure 2). The display can use effect sizes or intervals
   (Steegen et al., 2016, p. 709).
4. Consider whether better measurement could resolve an influential choice
   (Steegen et al., 2016, p. 709).

In one reanalysis, an interaction met the .05 criterion for just 7 of 120 combinations
(Steegen et al., 2016, p. 707). The authors propose no threshold for the share that would
establish an effect (Steegen et al., 2016, p. 710).

## Sources

- [Willroth & Atherton (2024)](preregistration.md#sources) on reporting departures from a plan.
- Coretta, S., Casillas, J. V., Roessig, S., et al. (2023). Multidimensional signals and analytic flexibility:
  Estimating degrees of freedom in human-speech analyses. Advances in Methods and Practices in Psychological Science,
  6(3). [doi:10.1177/25152459231162567](https://doi.org/10.1177/25152459231162567)
- [Roettger (2019)](phonetics.md#sources)
- Steegen, S., Tuerlinckx, F., Gelman, A., & Vanpaemel, W. (2016). Increasing transparency through a multiverse
  analysis. Perspectives on Psychological Science, 11(5), 702–712.
  [doi:10.1177/1745691616658637](https://doi.org/10.1177/1745691616658637)
- [Van den Akker et al. (2021)](preregistration.md#sources) on planning checks for existing data.
