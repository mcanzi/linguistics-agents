# Counts and rates

For event counts without a known upper limit, such as gestures in a recording, consider Poisson
regression (Winter & Bürkner, 2021, §4.2). When each [eligible context](corpora.md#denominators)
offers a choice between two variants, model the individual [binary responses](glmm.md)
(Winter & Bürkner, 2021, note 1) or the number of successes out of a known number of trials
([Bürkner, 2017, Table 3](bayesian.md#sources)).

## Preparing the table

- For each text, keep its word count and the number of hits, including zero hits
  ([Sönning & Egbert, 2026, Table 2](dispersion.md#sources)).
- Check whether the sampling rule excluded zeros or whether the recording scheme combined high
  values into one category, such as “10 or more” (Too et al., 2025, §5.2). The former can require
  a truncated count model and the latter a censored count model (Too et al., 2025, §5.2).
- Account for [related observations](related_observations.md) from the same speaker
  (Winter & Bürkner, 2021, §3.3). For example, in their gesture study, the authors let both the
  intercept and the effect of social context vary by speaker (Winter & Bürkner, 2021, §3.3).

## Fitting the model

With a log link, Poisson regression models the logarithm of the expected count
(Winter & Bürkner, 2021, Eq. 3). To model a rate, include the logarithm of the exposure as
an offset, a term with coefficient 1 (Winter & Bürkner, 2021, §3.4). A rate alone would give
the same zero for no gestures in ten seconds and no gestures in ten hours
(Winter & Bürkner, 2021, §4.1).

## Extra variation and zeros

1. Compare the conditional variance with the conditional mean, which are equal in a Poisson model
   (Too et al., 2025, §7.2). If the variance is larger, check for missing predictors or
   interactions (Too et al., 2025, §7.2).
2. A negative binomial model has an extra parameter for dispersion (Winter & Bürkner, 2021,
   §3.5). Winter and Bürkner (2021, §3.5) favour it when overdispersion is plausible.
   In lme4 see [`glmer.nb()`](https://lme4.github.io/lme4/reference/glmer.nb.html).
3. Compare observed and predicted numbers of zeros (Too et al., 2025, §8.1).
   In their simulation, the authors observed 281 zeros, the Poisson model predicted 199
   and the negative binomial model predicted 280 (Too et al., 2025, §8.1).
4. If excess zeros remain, consider how they arose (Too et al., 2025, §8). A hurdle model
   separates the chance of any occurrence from the distribution of positive counts
   (Too et al., 2025, §8.2). A zero-inflated model allows both the count process and a
   separate process to produce zeros (Too et al., 2025, §8.3).

Using the same observations to select a model and draw inferences can bias the results
(Too et al., 2025, note 2).

## Worked example

Suppose we observe the following counts in two registers.

| Register | Hits | Words | Rate per 1,000 words |
|---|---:|---:|---:|
| Casual | 12 | 2,000 | 6 |
| Formal | 30 | 10,000 | 3 |

```r
texts <- data.frame(formal = c(0, 1), hits = c(12, 30), words = c(2000, 10000))
fit <- glm(hits ~ formal + offset(log(words)), data = texts, family = poisson)
exp(coef(fit))
```

### Checks and reporting

The formal sample has 2.5 times as many hits and half the rate. The slope is log(0.5) ≈ −0.69.
The two fitted values reproduce the two counts exactly. For a fitted log rate model with a single
binary predictor, exponentiate the slope and its confidence limits to report the rate ratio and
its interval (Too et al., 2025, §7.2.1). For a [Bayesian model](bayesian.md), compare observed and
simulated counts using empirical cumulative distributions (Winter & Bürkner, 2021, §3.7).

## Sources

- [Bürkner (2017)](bayesian.md#sources) on binomial models.
- [Sönning & Egbert (2026)](dispersion.md#sources) on counts by text.
- Winter, B., & Bürkner, P.-C. (2021). Poisson regression for linguists: A tutorial introduction to modelling count
  data with brms. Language and Linguistics Compass, 15(11), e12439.
  [doi:10.1111/lnc3.12439](https://doi.org/10.1111/lnc3.12439). [Published article](https://paulbuerkner.com/publications/pdf/2021__Winter_Buerkner__Language_and_Linguistics_Compass.pdf).
- Too, M. A., Alter, U., & Flora, D. B. (2025). Modelling count data in psychological research: An applied tutorial.
  International Journal of Psychology, 60(2), e70018. [doi:10.1002/ijop.70018](https://doi.org/10.1002/ijop.70018).
