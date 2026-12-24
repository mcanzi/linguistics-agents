# Ordinal models

On an ordered [rating scale](ratings.md#worked-example), a higher category indicates more of
the property being judged. The steps can differ in size, especially near endpoints that
participants avoid (Veríssimo, 2021, p. 843).

## Distances between categories

A linear model fitted to scores 1 to 7 treats successive steps as equal
(Veríssimo, 2021, pp. 842–843). In a cumulative probit model, six thresholds divide a
latent normal distribution into seven categories (Veríssimo, 2021, Figure 3).
The probability of a rating of 4 is the area between the third and fourth thresholds
(Veríssimo, 2021, Figure 3).

Veríssimo (2021, pp. 844–846) simulated 1,000 ratings with unevenly spaced thresholds.
The model with equally spaced thresholds predicted too few 4s and too many 3s and 5s
(Veríssimo, 2021, Figure 4). Allowing the thresholds to vary in spacing reproduced the peak
at 4 (Veríssimo, 2021, Figure 4).

## Acceptability judgements

For a [preregistered analysis](preregistration.md#registering-a-study), specify the methods
and decision criteria in advance
([Willroth & Atherton, 2024, introduction](preregistration.md#sources)).

Veríssimo (2021, p. 847) fitted a cumulative probit model with a word order contrast
and random intercepts for participants and items. The code adapts that example for
a table with integer ratings from 1 to 7 and a factor called `condition`. It adds random slopes
because here each participant and each item occurs in every condition.
Choose the [random effects](mixed_models.md#random-effects) and
[contrasts](contrasts.md#from-means-to-contrasts) for your own design (Veríssimo, 2021, note 2).
Justify the [priors](bayesian.md#fitting-the-model)
([Kruschke, 2021, Table 1, step 1C](bayesian.md#sources)).

```r
library(brms)
ratings$rating <- ordered(ratings$rating, levels = 1:7)
fit <- brm(rating ~ condition + (1 + condition | participant) + (1 + condition | item),
           data = ratings, family = cumulative(link = "probit"), seed = 2026)
pp_check(fit, type = "bars")
conditional_effects(fit, effects = "condition", categorical = TRUE)
```

Compare predicted and observed counts for each category (Veríssimo, 2021, Figure 2b).
In the same study a Gaussian linear model predicted some impossible ratings above 7
and underestimated the concentration at 6 and 7 (Veríssimo, 2021, p. 843 and Figure 2a).

Interpret the latent difference alongside the predicted probabilities for each condition
(Veríssimo, 2021, p. 847). By default,
[`conditional_effects()`](https://paulbuerkner.com/brms/reference/conditional_effects.brmsfit.html)
leaves out the participant and item deviations.

| Published estimate | Veríssimo (2021, p. 847) |
|---|---|
| Noncanonical minus canonical word order on the latent scale | −0.68 SD |
| Predicted probability of 7 for canonical order | 64% |
| Predicted probability of 7 for noncanonical order | 37% |

[`ordinal::clmm()`](https://rdrr.io/cran/ordinal/man/clmm.html) fits cumulative link mixed models
by maximum likelihood with the Laplace approximation by default.

## Standardising ratings

For within-participant z-scores, subtract the participant’s mean and divide by their standard
deviation ([Sprouse & Almeida, 2017, §3.7, note 5](ratings.md#sources)).
Each one-point step then has width 1 / SD for that participant, provided the SD is positive.
If standardising acceptability judgements this way, base the scores on the same sentence
types for everyone ([Sprouse & Almeida, 2017, §3.3](ratings.md#sources)).

## Self-rated proficiency

The same self-rating can correspond to different measured proficiency across language groups
(Veríssimo, 2021, p. 843). Complement self-ratings with an objective measure where possible
(Veríssimo, 2021, Conclusions). For children see [language experience](participants.md#childrens-language-experience).

## Sources

- [Willroth & Atherton (2024)](preregistration.md#sources)
- [Kruschke (2021)](bayesian.md#sources)
- [Sprouse & Almeida (2017)](ratings.md#sources)
- Veríssimo, J. (2021). Analysis of rating scales: A pervasive problem in bilingualism research and
  a solution with Bayesian ordinal models. Bilingualism: Language and Cognition, 24(5), 842–848.
  [doi:10.1017/S1366728921000316](https://doi.org/10.1017/S1366728921000316)
