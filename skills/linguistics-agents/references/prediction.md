# Prediction and model comparison

Overfitting occurs when a model picks up chance patterns specific to the training data
(Yarkoni & Westfall, 2017, “To fit is to overfit”). In their example, the population relation
is linear (Yarkoni & Westfall, 2017, Figure 1). Replacing the straight line with a
polynomial of degree ten reduced training mean squared error from 0.47 to 0.25 but raised the test
error from 1.34 to 9.37 (Yarkoni & Westfall, 2017, Figure 1).

## Testing on data left out

- Apply the fitted equation to the test cases with the coefficients estimated on the training
  cases (Yarkoni & Westfall, 2017, note 4).
- In K-fold cross-validation, hold out each fold in turn and train on the remaining K − 1
  folds (de Rooij & Weeda, 2020, p. 250). Account for [related observations](related_observations.md),
  for example by grouping repeated measures by participant (de Rooij & Weeda, 2020, p. 251).
- De Rooij and Weeda (2020, p. 252) suggest ten folds as a starting point and fewer, such as
  five, for small samples of under about 40 observations. Repeat random splits until the
  proportion of wins for each model stabilises (de Rooij & Weeda, 2020, pp. 252–253).
- Keep predictor selection and standardisation inside the training folds
  (Yarkoni & Westfall, 2017, “Limitations”). Kriegeskorte et al. (2009, Figure 2b) obtained
  nearly perfect classification of Gaussian noise by selecting voxels on all the data.
  Selection on training data alone brought performance back to chance (Kriegeskorte et al.,
  2009, Example 1).
- The winning model’s error can be too optimistic (de Rooij & Weeda, 2020, p. 260).
  With very large datasets, reserve a test set and leave it untouched until the analysis is complete
  (Yarkoni & Westfall, 2017, “Cross-validated model selection”).

## Worked example

This R example compares a training mean with two linear models for new participants
(adapted from de Rooij & Weeda, 2020, pp. 250–251). It divides at least ten participants into ten
folds, each participant with complete numeric measurements `y`, `x1` and `x2`.

```r
set.seed(1)
id <- as.character(d$participant)
people <- unique(id)
k <- 10
stopifnot(length(people) >= k, !anyNA(id), all(nzchar(id)),
          all(is.finite(as.matrix(d[c("y", "x1", "x2")]))))
fold <- sample(rep(seq_len(k), length.out = length(people)))[match(id, people)]
formulas <- list(mean = y ~ 1, one = y ~ x1, two = y ~ x1 + x2)
predicted <- sapply(formulas, function(formula) {
  out <- numeric(nrow(d))
  for (i in seq_len(k)) {
    test <- fold == i
    fit <- lm(formula, data = d[!test, ], singular.ok = FALSE)
    out[test] <- predict(fit, newdata = d[test, ])
  }
  out
})
sqrt(colMeans((d$y - predicted)^2))
```

The root mean squared error (RMSE) here gives each row equal weight and has the unit of `y`
(de Rooij & Weeda, 2020, p. 250). For a [mixed model](mixed_models.md), the lme4 help for
`predict.merMod` describes how `allow.new.levels = TRUE` uses population values for new
levels and how `re.form = NA` excludes all random effects.

## Measuring success

- A correlation can miss a constant prediction error (de Rooij & Weeda, 2020, p. 250).
- For binary outcomes, conclusions can depend on whether you score probabilities or
  [classifications](text_measures.md#classifying-texts)
  (de Rooij & Weeda, 2020, Example 5).
- Judge the size of the gain even when the same model wins every time (de Rooij & Weeda, 2020, p. 260).
- A small real effect may fail to improve predictions (de Rooij & Weeda, 2020, p. 249).
  See [choosing predictors](choosing_predictors.md) for causal questions.

## Many predictors

The lasso penalises the sum of absolute slopes and can shrink some slopes to zero
(Yarkoni & Westfall, 2017, “Regularization”). It can improve on least squares with many
predictors relative to the sample size, but a large penalty can hurt prediction
(Yarkoni & Westfall, 2017, Figure 5). In nested cross-validation, choose the penalty
by cross-validation within each training set and score the resulting model on the
outer test fold (de Rooij & Weeda, 2020, p. 261).

To assess a group of predictors, compare predictions with and without the group
(Yarkoni & Westfall, 2017, “Increasing interpretability”). Models as different as
[forests](random_forests.md) and lasso regression can predict equally well and suggest
different interpretations (Yarkoni & Westfall, 2017, “Increasing interpretability”).

## Sources

- de Rooij, M., & Weeda, W. (2020). Cross-validation: A method every psychologist should know. Advances in Methods and
  Practices in Psychological Science, 3(2), 248–263.
  [doi:10.1177/2515245919898466](https://doi.org/10.1177/2515245919898466).
- Yarkoni, T., & Westfall, J. (2017). Choosing prediction over explanation in psychology: Lessons from machine learning.
  Perspectives on Psychological Science, 12(6), 1100–1122.
  [doi:10.1177/1745691617693393](https://doi.org/10.1177/1745691617693393).
- Kriegeskorte, N., Simmons, W. K., Bellgowan, P. S. F., & Baker, C. I. (2009). Circular analysis in systems
  neuroscience: The dangers of double dipping. Nature Neuroscience, 12(5), 535–540.
  [doi:10.1038/nn.2303](https://doi.org/10.1038/nn.2303). Read as the author manuscript.
