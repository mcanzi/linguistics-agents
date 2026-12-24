# Random forests

A random forest combines predictions from many trees by voting or averaging (Strobl et al., 2009,
p. 19). Each tree uses a sample of rows and considers a random set of predictors at each split
(Strobl et al., 2009, pp. 15–16). With many predictors and little information about the shape of the
relations, use a forest as a benchmark (Strobl et al., 2009, pp. 27–28). Prefer a simpler model if
it predicts as well on new data (Strobl et al., 2009, p. 28).

## Fitting and testing

- An out-of-bag prediction for a row uses only trees fitted without that row (Strobl et al., 2009,
  p. 19). For predictions about new speakers, keep all observations from each speaker together in
  [cross-validation](prediction.md#worked-example) ([de Rooij & Weeda, 2020, p. 251](prediction.md#sources)).
- Tune `mtry`, the number of predictors considered per split, by cross-validation (Strobl et al.,
  2026, §2.4). If the leading predictors change rank across random seeds, try more trees
  (Strobl et al., 2026, §2.4). Record the [seed](rendering.md#random-numbers) and the settings.
- Gini importance favours continuous predictors and factors with many levels (Strobl et al., 2009,
  p. 30). For mixed predictor types, Strobl et al. (2009, p. 30) recommend conditional inference
  trees and sampling without replacement, as in `party::cforest()`.

## Variable importance

For classification, permutation importance measures how much out-of-bag accuracy falls on average
across trees when one predictor is shuffled (Strobl et al., 2008, equation 1). In a simulation, a
predictor with a zero coefficient scored highly because it correlated with three influential predictors
(Strobl et al., 2008, Table 1 and Figure 3).

Conditional permutation shuffles values within groups defined by other predictors (Strobl et al.,
2008, §2.5). Compare both rankings because the conditional measure can overcorrect (Strobl et al.,
2026, §2.5). Treat the ranking as descriptive (Strobl et al., 2009, pp. 30–31). Avoid testing
predictors selected by the forest on the same data (Strobl et al., 2026, note 5).

## Interactions

In an artificial example, Gries (2020, §3.1) improved classification by adding factors that encoded
pairs of predictors. Such pairs can rank highly even when the predictors have only additive effects
on the log odds (Strobl et al., 2026, Figure 4A).

A partial dependence plot sets one predictor to each value in turn across all rows and averages
the predictions at each value (Strobl et al., 2026, §2.5). Plot the curves for individual rows
and colour them by group to see whether opposite slopes cancel in the average (Strobl et al.,
2026, Figures 1 and 2).

## Averaging predictions

Report the weights used to average over other predictors (Sönning & Grafmiller, 2024, §5.2).
Sönning and Grafmiller (2024, §5.3) suggest equal weights for genres when their proportions
reflect corpus design and observed proportions for linguistic features such as noun type.

In the genre “learned”, Sönning and Grafmiller (2024, Tables 4 and 5) report these
s-genitive probabilities with the same weights for both animacy classes.

| Weights for common and proper nouns | Animate possessor | Inanimate possessor | Difference |
| --- | ---: | ---: | ---: |
| Equal, 50% each (Table 5) | 0.67 | 0.10 | 0.57 |
| Observed, 78% and 22% (Table 5) | 0.56 | 0.06 | 0.50 |

Their analysis ignored [clustering](related_observations.md) by source text and repeated
possessor head nouns (Sönning & Grafmiller, 2024, §8).

## Sources

- Gries, S. Th. (2020). On classification trees and random forests in corpus linguistics: Some words of caution and
  suggestions for improvement. Corpus Linguistics and Linguistic Theory, 16(3), 617–647.
  [doi:10.1515/cllt-2018-0078](https://doi.org/10.1515/cllt-2018-0078)
- Sönning, L., & Grafmiller, J. (2024). Seeing the wood for the trees: Predictive margins for random forests. Corpus
  Linguistics and Linguistic Theory, 20(1), 153–181.
  [doi:10.1515/cllt-2022-0083](https://doi.org/10.1515/cllt-2022-0083).
  Read as the [accepted manuscript](https://fis.uni-bamberg.de/entities/publication/1a023aa1-b0d0-449f-994a-e1229078e7b3/fisba96274.pdf).
- Strobl, C., Boulesteix, A.-L., Kneib, T., Augustin, T., & Zeileis, A. (2008). Conditional variable importance for
  random forests. BMC Bioinformatics, 9, 307. [doi:10.1186/1471-2105-9-307](https://doi.org/10.1186/1471-2105-9-307)
- Strobl, C., Malley, J., & Tutz, G. (2009). An introduction to recursive partitioning: Rationale, application, and
  characteristics of classification and regression trees, bagging, and random forests. Psychological Methods, 14(4),
  323–348. [doi:10.1037/a0016973](https://doi.org/10.1037/a0016973). Read as the
  [technical report](https://epub.ub.uni-muenchen.de/10589/1/partitioning.pdf).
- Strobl, C., Rothacher, Y., Theiler, S., & Henninger, M. (2026). Detecting interactions with random forests: A comment
  on Gries' words of caution and suggestions for improvement. Corpus Linguistics and Linguistic Theory, 22(1), 1–26.
  [doi:10.1515/cllt-2024-0028](https://doi.org/10.1515/cllt-2024-0028)
