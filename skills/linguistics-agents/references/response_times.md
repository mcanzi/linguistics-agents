# Response times and accuracy

See [exclusions](experiments.md#participants-and-exclusions) and [analysis choices](analysis_choices.md).

## Accuracy and response times

Each response can supply both a time and an accuracy score (De Boeck & Jeon, 2019, p. 4).
A model of the two outcomes asks a different question from one that predicts accuracy from the time
taken (De Boeck & Jeon, 2019, pp. 2 and 4). See [binary accuracy](glmm.md#participants-and-items).

Giving people more time can improve accuracy (De Boeck & Jeon, 2019, p. 8).
Yet for easy items the faster responses can be more accurate, even after accounting for differences
between people and items (De Boeck & Jeon, 2019, p. 8).

In a diffusion model for two choices, evidence accumulates until it reaches one of two boundaries
(De Boeck & Jeon, 2019, p. 5). Moving the boundaries further apart models greater caution and can
make responses slower and more accurate (De Boeck & Jeon, 2019, p. 5). The assumption of a single
process suits quick choices better than complex reasoning (De Boeck & Jeon, 2019, p. 5).

## Scale of response times

Choose the scale from the theoretical prediction before testing for an interaction
(Lo & Andrews, 2015, pp. 12–14). Lo and Andrews (2015, p. 3) illustrate the choice with
hypothetical times for recognising a word after a related or unrelated prime.

| Group | Related | Unrelated | Difference | Ratio | Source |
|---|---:|---:|---:|---:|---|
| Younger adults | 600 ms | 700 ms | 100 ms | 1.17 | Lo & Andrews, 2015, p. 3 |
| Older adults | 780 ms | 910 ms | 130 ms | 1.17 | Lo & Andrews, 2015, p. 3 |

The difference increases by 30 ms with age group, yet both ratios equal 7/6.

- For differences in mean milliseconds, Lo and Andrews (2015, p. 7) fit Gamma and inverse Gaussian
  mixed models with an identity link to correct response times.
- For ratios of conditional means, use a log link (Lo & Andrews, 2015, p. 7, note 3).
  Taking the logarithm of each time instead models the mean of the log times
  (Lo & Andrews, 2015, p. 7, note 3).
- In the [R example](glmm.md), the corresponding Gamma model uses `rt_ms` in place of `correct`
  and `family = Gamma(link = "identity")` (R help for `stats::family` and `lme4::glmer`).
- Fit Gamma and inverse Gaussian models with lme4 2.1-0 or later. Earlier versions could substantially bias the
  random effect variances, and their log-likelihoods were too large by 2, which affects comparisons
  with linear models ([lme4 news, 2.1-0](https://cran.r-project.org/web/packages/lme4/news.html)).
- Plot residuals against fitted values to see whether the spread increases with the fitted time
  (Lo & Andrews, 2015, Figure 3). Compare AIC across distributions fitted to the same response
  on the same scale (Lo & Andrews, 2015, p. 9, note 4).
- Response time distributions can be hard to distinguish, and their relation to cognitive
  processes can be unclear (De Boeck & Jeon, 2019, p. 3).

## Worked example

Suppose 12 trials yield eight correct responses, two incorrect responses and two confirmed timeouts.
All recorded responses fall within the time limit.

| Question | Calculation |
|---|---|
| How often did the participant give a correct answer within the time limit? | 8 / 12 = 66.67% |
| How often was a recorded answer correct? | 8 / 10 = 80% |

A response time analysis restricted to correct answers starts with eight trials.

### Checks and reporting

Set [exclusion criteria](experiments.md#participants-and-exclusions) before collecting confirmatory
data ([Roettger, 2019, §5.3](phonetics.md#sources)). For a change to a registered cutoff,
say when you changed it and which results you had seen
([Willroth & Atherton, 2024, “Timing of deviation”](preregistration.md#sources)).
Report how many values are missing for each outcome
([Huebner et al., 2020, Table 5, point 5](cleaning.md#sources)).

## Sources

- De Boeck, P., & Jeon, M. (2019). An overview of models for response times and processes in cognitive tests.
  Frontiers in Psychology, 10, 102. [doi:10.3389/fpsyg.2019.00102](https://doi.org/10.3389/fpsyg.2019.00102).
- Lo, S., & Andrews, S. (2015). To transform or not to transform: Using generalized linear mixed models to
  analyse reaction time data. Frontiers in Psychology, 6, 1171.
  [doi:10.3389/fpsyg.2015.01171](https://doi.org/10.3389/fpsyg.2015.01171)
