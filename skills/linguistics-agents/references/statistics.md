# Statistics

The researcher chooses the analysis. Explain the options and consequences, write the code, report the software's
results and warnings, and record decisions in `decisions.md`. State in the paper which choices followed inspection
of the results.

## Planning the model

Before inspecting the outcome, specify the dependent variable and its transformation, the fixed effects from the
research questions, the random effects from the design, the coding of each factor, the exclusion rules, and how
models will be compared. When there is a preregistration, the analysis follows it and every departure is reported
([experiments.md](experiments.md)).

- Factors get explicit contrasts (`contrasts(tokens$stress) <- contr.sum(2)`, or treatment coding with a named
  reference level), and the paper says which.
- Continuous predictors are centred, and often scaled, which also helps models converge.
- Reaction times and durations are often skewed. Whether to log-transform, or to use another distribution, is the
  researcher's choice, made in advance.

## Mixed models

Participants and items (words, sentences, speakers as stimuli) are both samples, so both get random effects. Random
slopes depend on the design. A predictor that varies within participants can have a by-participant slope.

```r
library(lmerTest)
fit <- lmer(log_rt ~ condition + (1 + condition | participant) + (1 + condition | item), data = trials)
```

Two approaches to the random effects are in use. One keeps the most complex structure the design justifies and
simplifies it only when the model does not converge. The other selects the structure with likelihood ratio tests
and keeps what the data support. In simulations by Matuschek et al. (2017), the most complex structure lost power
when some random slopes were small, while backward selection had a similar Type I error rate and more power. They
tested each simplification at α = 0.2, since 0.05 penalises complexity too strongly in model selection. Meteyard
and Davies (2020) consider both approaches reasonable. The researcher chooses, ideally before seeing the data, and
the paper says which approach was used and why.

Other outcomes may call for `glmer(..., family = binomial)` for accuracy, ordinal models such as
`ordinal::clmm()` for rating scales, and generalised additive mixed models (`mgcv`) for formant or f0 trajectories.
Bayesian models (`brms`) are an option when the researcher wants them, with priors that are reported.

## Convergence and singular fits

Report warnings and discuss the options with the researcher before dropping terms. For convergence
warnings in an `lme4` linear mixed model, try the following checks.

1. Check the model specification and the data for coding errors, too few observations per level, predictors on very
   different scales.
2. Centre and scale continuous predictors.
3. Tighten the optimiser's tolerances.
4. Restart the fit from the estimates it reached using `update(fit, start = getME(fit, "theta"))`.
5. Fit the model with every available optimiser, `allFit(fit)`. Agreement on the likelihood
   and parameter estimates across optimisers suggests a false alarm. Report failed fits too.

A model can converge and still be singular. `lme4::isSingular(fit)` checks whether a random effect or
a linear combination of random effects has estimated variance near zero. With three or more random
effects for a grouping factor, individual variances can be positive and all correlations well inside
the range from −1 to 1. Use `lme4::rePCA(fit)` to inspect the estimated variation along each component.
Discuss which slopes and correlations the design supports before simplifying the model.
Each fitted model, its warnings and the reason for the next step go into the analysis
document and `decisions.md`. In a preregistered study, the plan fixes the order of these steps in advance
([experiments.md](experiments.md)).

## Model comparison and p values

For Gaussian linear mixed models fitted with `lmer()`, use the same observations and response in both models.

- To compare nested fixed effects, keep the random effects unchanged. By default, `anova(fit_reduced, fit_full)`
  uses maximum likelihood to refit models originally fitted by REML.
- With identical fixed effects, two nested random effects structures fitted by REML can be compared
  with `anova(fit_reduced, fit_full, refit = FALSE)`. A variance of zero lies on the boundary, so the
  usual chi-squared approximation for a likelihood ratio test can be inaccurate.
- For tests of fixed effects in the final REML fit, report the degrees of freedom method, such as
  Satterthwaite or Kenward-Roger in `lmerTest`. For generalised mixed models, choose a test suited
  to the fitted model and report its assumptions.
- Planned contrasts and their correction for multiple comparisons (`emmeans`) are decided in advance by the
  researcher.

## Power

Estimate power for mixed models by [simulation](power.md), ideally from pilot data. Brysbaert and Stevens advise against
basing it on effect sizes from published studies. They recommend at least 1,600 observations per condition in designs
with repeated measures where every item appears in every condition, and more when items differ between conditions.
Adding participants alone does not make up for few items, since power then levels off, so both numbers are planned
(Meteyard & Davies 2020).

## Researcher degrees of freedom

Trying several analyses and reporting the one that gives a significant result inflates false positives, most often
without anyone intending it. Roettger (2019) simulated a phonetic study with no true effect. The simulation tested three acoustic
measures and included a binary covariate as a main effect or in an interaction. At a nominal rate of 5%,
at least one result was significant in 31.5% of data sets. When the measures were correlated (r = .50),
the proportion was 28%. Correlated measures
therefore still need a correction for multiple comparisons.

Every choice that could have gone otherwise (the measure, the exclusions, the transformation, the model) is fixed
in advance, or reported with the alternatives that were tried. Analyses that were not planned are reported as
exploratory, and their results are hypotheses to test on new data. Corpus studies can be preregistered too, before
the analysis.

## Sensitivity to analysis choices

Ask which alternative the researcher wants to compare and what difference would change their interpretation.
Record the choice and what they have seen. Keep the primary analysis. For each approved alternative, change
the specified exclusion, transformation or model term and keep the other choices fixed where possible.

Give each fit a name. Save the retained sample sizes, estimate and uncertainty together and record warnings or
failed fits. Compare the same contrast in the same units. If the alternatives answer different questions, explain
the difference before comparing them. Report all attempts and say whether the direction or magnitude changes
the interpretation. Label choices made after seeing the results as exploratory.

### With project tools

The [reaction time example](../assets/examples/experiment/README.md) fits the same model with and without
the training participant and checks both reported changes against one table.

## Reporting

Meteyard and Davies (2020) sampled 400 papers and excluded 17. Their reporting guidance covers
the following points.

- The software and package versions, data cleaning, exclusions with their counts, and transformations.
- Any power analysis done in advance, with the effect sizes and variances it assumed.
- Whether the model meets its assumptions, checked by plotting the residuals and the random effects.
- The sample as the number of observations and of each grouping unit (participants, items, speakers).
- Why the researcher chose the random effects, how models were compared or selected, and in which order.
- Every model that did not converge, and the reason for each simplification.
- The final model formula and a measure of fit. Give the estimate, SE or CI, test statistic and any p value
  for each fixed effect. Give the SD or variance of each random effect and any estimated correlations.
- The analysis code and, where the consent allows, the data.

All numbers come from inline code ([reproducibility.md](reproducibility.md)), rounded as the journal's style says.

## Sources

- Brysbaert, M., & Stevens, M. (2018). Power analysis and effect size in mixed effects models: A tutorial. *Journal
  of Cognition*, 1(1), 9. <https://doi.org/10.5334/joc.10>
- Bates, D., Maechler, M., Bolker, B., & Walker, S. lme4: Assessing convergence for fitted models (`?convergence`).
  <https://rdrr.io/cran/lme4/man/convergence.html>
- Matuschek, H., Kliegl, R., Vasishth, S., Baayen, H., & Bates, D. (2017). Balancing Type I error and power in linear
  mixed models. *Journal of Memory and Language*, 94, 305–315. <https://doi.org/10.1016/j.jml.2017.01.001>
- Meteyard, L., & Davies, R. A. I. (2020). Best practice guidance for linear mixed-effects models in psychological
  science. *Journal of Memory and Language*, 112, 104092. <https://doi.org/10.1016/j.jml.2020.104092>
- Roettger, T. B. (2019). Researcher degrees of freedom in phonetic research. *Laboratory Phonology*, 10(1), 1.
  <https://doi.org/10.5334/labphon.147>
