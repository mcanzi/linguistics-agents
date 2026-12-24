# Bayesian models

A posterior distribution combines the likelihood with a prior. In a Bayesian [mixed model](mixed_models.md)
the intercept and slopes can vary across several grouping factors (Bürkner, 2017, §§2 and 4.3).
For [posterior summaries](posterior.md), see the distinction between estimating a difference
and deciding whether it is negligible.

## Fitting the model

1. Describe the response and predictors, the likelihood and each parameter, including how the group
   effects covary (Kruschke, 2021, Table 1, step 1A–B). For a [binary response](mixed_models.md#models-for-other-outcomes),
   brms includes a Bernoulli model with a logit link (Bürkner, 2017, §4.4).
2. Specify priors for the coefficients and for the standard deviations and correlations of the group effects
   (Bürkner, 2017, §§2.1 and 4.5). Justify each prior (Kruschke, 2021, Table 1, step 1C).
   For example, suppose the model below has [condition codes](contrast_coding.md) −0.5 and +0.5.
   With participant and item deviations set to zero, the difference in log odds between the second
   and first conditions equals the population slope. With codes −1 and +1 it equals twice that slope.
3. Simulate responses from the priors and check them against what you know about the outcome
   (Kruschke, 2021, Table 1, step 1E).
4. Run multiple chains (Bürkner, 2017, §5). Check trace plots, R̂ and effective sample sizes (Bürkner, 2017,
   §4.7). Divergences after warmup can bias the draws (Bürkner, 2017, §4.6).
5. Compare data simulated from the posterior predictive distribution with the observations (Bürkner, 2017, §3).
   For example, compare the cumulative distributions of observed and simulated [counts](counts.md)
   ([Winter & Bürkner, 2021, §3.7](counts.md#sources)).

```r
library(brms)
priors <- c(prior(normal(0, 1.5), class = "Intercept"), prior(normal(0, 1), class = "b"),
            prior(exponential(1), class = "sd"), prior(lkj(2), class = "cor"))
formula <- bf(correct ~ condition + (1 + condition | participant) + (1 + condition | item))
from_priors <- brm(formula, data = trials, family = bernoulli(), prior = priors, sample_prior = "only", seed = 2026)
pp_check(from_priors, type = "bars")
fit <- update(from_priors, sample_prior = "no", seed = 2026)
pp_check(fit, type = "bars")
```

The prior values illustrate the syntax. In this example the intercept and slopes are on the log odds scale.
The `sd` prior concerns variation across groups and the LKJ prior concerns correlation matrices
(Bürkner, 2017, §2.1).

## Reporting

- Report R̂ and the effective sample size for each parameter and derived quantity
  (Kruschke, 2021, Table 1, step 2B–C). For stable estimates of the limits of a highest density interval,
  Kruschke (2021, “Reporting details of the computation”) suggests an effective sample size of at least 10,000.
- Give the [estimate and credible interval](posterior.md#describing-the-posterior) for each
  [contrast](contrasts.md) (Kruschke, 2021, Table 1, step 3B).
- Show how estimates change under other plausible priors (Kruschke, 2021, Table 1, step 5A–C).
  If comparing models with a Bayes factor, report it for each set of parameter priors and give
  posterior model probabilities for several prior model probabilities (Kruschke, 2021, Table 1, step 5D).
  For example, a Bayes factor of 10 in favour of the null turns a prior probability of .50 for
  the null into .91 and one of .05 into .34 (Kruschke, 2021, Figure 1a).
- Record the software versions and seed (Kruschke, 2021, Table 1, step 6B and H).
  Share the script and permitted data, or supply invented data of the same form if the originals
  cannot be shared (Kruschke, 2021, Table 1, step 6C).

## Sources

- Bürkner, P.-C. (2017). brms: An R package for Bayesian multilevel models using Stan.
  Journal of Statistical Software, 80(1), 1–28.
  [doi:10.18637/jss.v080.i01](https://doi.org/10.18637/jss.v080.i01)
- Kruschke, J. K. (2021). Bayesian analysis reporting guidelines. Nature Human Behaviour, 5(10), 1282–1291.
  [doi:10.1038/s41562-021-01177-7](https://doi.org/10.1038/s41562-021-01177-7)
