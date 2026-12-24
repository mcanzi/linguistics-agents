# Convergence and singular fits

Report warnings and discuss the options with the researcher before dropping terms. See
[mixed models](mixed_models.md) and [diagnostics](diagnostics.md).

## Checks in lme4

For a linear mixed model, the [convergence manual](https://lme4.github.io/lme4/reference/convergence.html)
describes the following checks.

1. Check the model specification and the data. Look for participants or items with few observations in
   some conditions (Barr et al., 2013, “Coping with failures to converge”).
2. Centre and scale continuous predictors.
3. Tighten the optimiser’s stopping tolerances.
4. Restart from the fitted values with `update(fit, start = lme4::getME(fit, "theta"))`. For `glmer()`
   fits use `lme4::getME(fit, c("theta", "fixef"))`.
5. Try the available optimisers with `lme4::allFit(fit)`. If all converge to practically equivalent
   estimates and likelihoods, the warning may be a false alarm.

[`lme4::isSingular(fit)`](https://lme4.github.io/lme4/reference/isSingular.html) checks for a random effect
or a linear combination of random effects with estimated variance near zero. With three or more random
effects for a grouping factor, a fit can be singular even when individual variances are positive and
correlations far from −1 and 1. `lme4::rePCA(fit)` gives the standard deviations of the orthogonal components.

## Simplifying the model

For binary outcomes check for [separation](glmm.md#from-responses-to-probabilities) (Kimball et al.,
2019, §1.4). In two examples with quasi-separation, Bayesian fits with weakly informative priors
retained the planned random effects (Kimball et al., 2019, §§3.3–4).

For a confirmatory linear mixed model, try removing random effect correlations while keeping the
slope for the effect under test (Barr et al., 2013, “Coping with failures to converge”).
The result can depend on predictor coding, and deviation codes such as −0.5 and 0.5 are generally preferable
to 0 and 1 (Barr et al., 2013, note 12).

In lme4, `(1 + x || participant)` removes the correlations only when `x` is numeric. With a factor, it still
fits correlated effects for the factor levels (`?lme4::lmer`). Code the contrast as a numeric column or, from
lme4 2.0-1, write `diag(1 + condition | participant)`. Check the result with `lme4::VarCorr(fit)`.

If the model cannot fit all the slopes of interest together, separate models can each retain the slope under test and
the same fixed effects (Barr et al., 2013, “Coping with failures to converge”).

Report each formula, whether it converged and why the model was simplified
([Meteyard & Davies, 2020, Table 7](statistics.md#sources)). In this skill, record decisions
in `decisions.md`. For [preregistration](preregistration.md#registering-a-study), state in advance how to
respond to each possible outcome of a check ([Willroth & Atherton, 2024, “Preventing deviations and unregistered steps”](preregistration.md#sources)).

## Sources

- [Barr et al. (2013)](mixed_models.md#sources) on nonconverging models.
- [Meteyard & Davies (2020)](statistics.md#sources) on reporting convergence.
- [Willroth & Atherton (2024)](preregistration.md#sources) on conditional decisions.
- [Kimball et al. (2019)](glmm.md#sources) on separation, a cause of nonconvergence in binary data.

## Technical references

- Bates, D., Maechler, M., Bolker, B., & Walker, S. lme4: Assessing convergence for fitted models (`?convergence`).
  <https://lme4.github.io/lme4/reference/convergence.html>
- lme4. Test fitted model for (near) singularity. <https://lme4.github.io/lme4/reference/isSingular.html>
