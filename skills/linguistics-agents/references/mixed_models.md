# Mixed models

Random intercepts and slopes let the baseline and the effect of a predictor vary between
[participants or items](related_observations.md#finding-the-groups) (Barr et al., 2013, equations 2–4).

## Random effects

For a confirmatory test, Barr et al. (2013, “Identifying the maximal random effects structure”) start
with the fullest model the design permits.

| Linear mixed model design | Terms for that unit | Barr et al. (2013) |
|---|---|---|
| One observation per unit | Neither intercept nor slope | Identifying the maximal random effects structure |
| Repeated observations, constant condition within unit | Intercept | Equation 4 |
| Several observations per condition within each unit | Intercept and condition slope | Equation 3 |
| One observation per condition per unit | Intercept, as all slopes together would confound condition variation with residual error | Identifying the maximal random effects structure |
| All factors vary within units, with replication in each cell | Include slopes for interactions too | General discussion, note 11 |

With [fewer than five groups](related_observations.md#few-groups), the variance between them is hard to estimate.

In this constructed example, each participant sees several items per condition and several
participants see each item in each condition.

```r
library(lmerTest)
fit <- lmer(log_rt ~ condition + (1 + condition | participant) + (1 + condition | item), data = trials)
```

Barr et al. (2013, Table 6) simulated 24 participants and 24 items with condition varying within both.
At a nominal 5%, likelihood ratio tests gave 49.8% false positives with random intercepts alone
and 5.6% with their maximal strategy (Barr et al., 2013, Table 6).

Another approach selects random effects by fit ([Meteyard & Davies, 2020, §4.1.4](statistics.md#sources)).
With 50 participants, 20 items and small random slopes, backward selection by likelihood ratio tests
at α = .20 gave more power than the maximal model and could exceed the nominal 5% false positive rate
for the fixed effect (Matuschek et al., 2017, Figure 1).

Barr et al. (2013, “Random effects for control predictors”) tentatively suggest that slopes for
controls may be unnecessary when the controls do not interact with the predictor of interest.
Justify any [simplifications](convergence.md) (Barr et al., 2013, “Reporting results”).

## Models for other outcomes

| Outcome | Example model | Source |
|---|---|---|
| One of two categories per trial | [Logistic regression](glmm.md) | [Bürkner, 2017, §4.4](bayesian.md#sources) |
| Successes out of a known number of trials | Binomial regression | [Bürkner, 2017, Table 3](bayesian.md#sources) |
| Number of occurrences | [Poisson or negative binomial regression](counts.md) | [Bürkner, 2017, §4.4](bayesian.md#sources) |
| Ordered categories | [Cumulative model](ordinal_models.md) | [Bürkner, 2017, §4.8](bayesian.md#sources) |
| One of several unordered categories | `categorical()` in brms | [Bürkner, 2017, §4.4](bayesian.md#sources) |
| Continuous proportion strictly between 0 and 1 | Beta regression | Douma & Weedon, 2019, §3.1.2 |
| Continuous proportion with genuine zeros or ones | Beta model with separate probabilities for the endpoints | Douma & Weedon, 2019, §5.2 |

To rescale a continuous slider position to the unit interval, subtract the minimum and divide by
the scale width (Douma & Weedon, 2019, §3.1.2). For binary trials, beta regression on
proportions alone loses the trial counts (Douma & Weedon, 2019, §3.1.2).

For nonlinear relations see [additive models](gamms.md) and for averaged brain responses
[ERP contrasts](erp_analysis.md#amplitude-latency-and-inference).

## Model comparison and p values

For multiple tests see [counting tests](erp_analysis.md#counting-tests).

For a likelihood ratio test of fixed effects in a linear mixed model, compare nested models with the same
random effects and residual structure (Kuznetsova et al., 2017, §2).
By default, [lme4’s `anova()`](https://rdrr.io/cran/lme4/man/merMod-class.html) refits REML models
by maximum likelihood for the comparison.

In lmerTest, `anova(fit)` and `summary(fit)` support Satterthwaite and Kenward–Roger approximations
(Kuznetsova et al., 2017, §§8.2–8.3).
In 1,000 simulations of an incomplete block design with no treatment effect, both F tests rejected
near the nominal rate, whereas the likelihood ratio test rejected too often
(Kuznetsova et al., 2017, §3, Figure 1).

## Sources

- Barr, D. J., Levy, R., Scheepers, C., & Tily, H. J. (2013). Random effects structure for confirmatory hypothesis
  testing: Keep it maximal. Journal of Memory and Language, 68(3), 255–278.
  [doi:10.1016/j.jml.2012.11.001](https://doi.org/10.1016/j.jml.2012.11.001). Read as the author manuscript.
- Douma, J. C., & Weedon, J. T. (2019). Analysing continuous proportions in ecology and evolution:
  A practical introduction to beta and Dirichlet regression. Methods in Ecology and Evolution, 10(9), 1412–1430.
  [doi:10.1111/2041-210X.13234](https://doi.org/10.1111/2041-210X.13234)
- Kuznetsova, A., Brockhoff, P. B., & Christensen, R. H. B. (2017). lmerTest package: Tests in linear mixed
  effects models. Journal of Statistical Software, 82(13), 1–26.
  [doi:10.18637/jss.v082.i13](https://doi.org/10.18637/jss.v082.i13)
- Matuschek, H., Kliegl, R., Vasishth, S., Baayen, H., & Bates, D. (2017). Balancing Type I error and power in linear
  mixed models. Journal of Memory and Language, 94, 305–315. <https://doi.org/10.1016/j.jml.2017.01.001>
- [Meteyard & Davies (2020)](statistics.md#sources)
