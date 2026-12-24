# Generalised linear mixed models

For a binary response such as a correct or incorrect answer, a mixed logistic model can estimate the
probability of a correct answer on each trial (Kimball et al., 2019, equation 1.1).
In this example, each participant sees several items per condition and several participants see each item
in each condition. Here `correct` is 1 for a correct response and 0 for an error. For
[omissions](response_times.md#worked-example), [counts](counts.md) and [ordered categories](ordinal_models.md)
see the separate guides.

```r
fit <- lme4::glmer(correct ~ condition + (1 + condition | participant) + (1 + condition | item),
                   data = trials, family = binomial)
```

## Participants and items

Keep one row per response with participant and item identifiers (Quené & van den Bergh, 2008, p. 420).
Aggregating over items loses the identity of the items behind each proportion
(Quené & van den Bergh, 2008, “Binomial data”). In a crossed model with random intercepts,
responses from the same participant share a participant effect and responses to the same item
share an item effect (Quené & van den Bergh, 2008, equation 12).

### Speaker intercepts

A speaker’s random intercept estimates how far the speaker’s baseline departs from the prediction
given the fixed effects (Drager & Hay, 2012, pp. 6–7). In their model of F3, including gender
made the comparison relative to speakers of the same gender, holding the other predictors fixed
(Drager & Hay, 2012, Table 2).

Patterns in word intercepts can suggest predictors to explore, such as syllable count
(Drager & Hay, 2012, pp. 9–10). When using estimated speaker intercepts to predict another outcome,
use the same speakers in both models and leave the second outcome out of the first model’s predictors
(Drager & Hay, 2012, p. 18, rules 1 and 3). The association depends on the fixed effects in
both models (Drager & Hay, 2012, p. 18, rule 2).

## From responses to probabilities

A mixed logistic regression has a binomial response with a logit link. For a trial with success probability *p*, the
odds are *p* / (1 − *p*). The model expresses the natural logarithm of those odds as a sum of fixed and random
effects (Kimball et al., 2019, equation 1.1). A negative sum gives a probability below .50.

In a model with a single binary predictor, complete separation occurs if one group has only successes
and the other only failures (Kimball et al., 2019, Table 1).
If the second group has both outcomes, the pattern is quasi-separation
(Kimball et al., 2019, Table 1). Both can produce extreme maximum likelihood estimates or prevent
convergence (Kimball et al., 2019, §2.1).

Check the proportion of successes at each level of each factor (Kimball et al., 2019, §1.4).
Group averages can hide participants who give the same response on every trial
in a condition (Kimball et al., 2019, Tables 4–5). For example,
participant 202 made no errors on no-go trials in either condition (Kimball et al., 2019, Table 5).
Weakly informative
[priors](bayesian.md#fitting-the-model) can limit extreme estimates (Kimball et al., 2019, §2.2).
For [convergence problems](convergence.md), a simpler model may be easier to fit without describing
the data better (Kimball et al., 2019, §1.4).

## Worked example

Suppose changing the condition adds log(2) to the fitted log odds for a given participant and item. What change in
probability does that imply? Apply the same odds ratio at two starting values.

| Initial probability | Initial odds | Doubled odds | New probability |
|---|---:|---:|---:|
| .50 | 1 | 2 | 2 / 3 ≈ .67 |
| .80 | 4 | 8 | 8 / 9 ≈ .89 |

### Checks and reporting

Divide the new odds by one plus the new odds. The increases are about 17 and 9 percentage points.

In simulated data, letting participant variance differ
between conditions increased the standard error of the low condition’s log odds from 0.304 to 0.405
(Quené & van den Bergh, 2008, Table 4, models 13 and 14).

## Sources

- Drager, K., & Hay, J. (2012). Exploiting random intercepts: Two case studies in sociophonetics. Language
  Variation and Change, 24(1), 59–78.
  [doi:10.1017/S0954394512000014](https://doi.org/10.1017/S0954394512000014). Page numbers refer to the author manuscript.
- Quené, H., & van den Bergh, H. (2008). Examples of mixed-effects modeling with crossed random effects and with
  binomial data. Journal of Memory and Language, 59(4), 413–425.
  [doi:10.1016/j.jml.2008.02.002](https://doi.org/10.1016/j.jml.2008.02.002).
- Kimball, A. E., Shantz, K., Eager, C., & Roy, J. (2019). Confronting quasi-separation in logistic mixed effects for
  linguistic data: A Bayesian approach. Journal of Quantitative Linguistics, 26(3), 231–255.
  [doi:10.1080/09296174.2018.1499457](https://doi.org/10.1080/09296174.2018.1499457). Read as the
  [author manuscript](https://arxiv.org/pdf/1611.00083v3).
