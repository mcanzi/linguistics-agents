# Correlated predictors

Collinearity means that a linear combination of other predictors accounts for much of the variation in a predictor
(Vanhove, 2021, p. 1). For example, a word frequent in American English may also be frequent in British English
(Tomaschek et al., 2018, §2). When the two counts track each other closely, the sample gives little information
about differences in one count at a fixed value of the other (Vanhove, 2021, pp. 2–3).

## Consequences

In an additive linear regression, a slope compares mean outcomes for groups one unit apart on that predictor
and alike on all the others (Vanhove, 2021, p. 5). For example, the association between grammar and reading
scores at a fixed vocabulary score can differ from the association across all learners
(Vanhove, 2021, p. 7, “Dropping collinear predictors”).

Vanhove (2021, equation 1 and Figure 5) simulated 10,000 samples of 50 observations at each of two predictor
correlations, 0 and .98, keeping both slopes fixed. At .98 the estimates of the first slope varied more and
sometimes had the wrong sign, but still averaged around the true value of 0.40 (Vanhove, 2021, Figure 5).
The wider confidence intervals reflected this uncertainty (Vanhove, 2021, Figure 6).

Tomaschek et al. (2018, §2, Figure 1) held the correlations with the outcome fixed as they varied the correlation
between predictors. In that design, the underlying slopes can change too (Vanhove, 2021, p. 2, note 1).
The large slopes of opposite sign in Figure 1 therefore illustrate a different comparison from the variation
across samples in Vanhove (2021, Figure 5).

## Detecting it

Tomaschek et al. (2018, §4) examine collinearity in a study of vowel duration. Vanhove (2021, p. 1) advises
against routine screening.

- A matrix of pairwise correlations can miss a predictor that depends on several others together
  (Tomaschek et al., 2018, §§4.1–4.2).
- A predictor’s variance inflation factor is 1 / (1 − R²), with R² from regressing it on the others
  (Tomaschek et al., 2018, §4.2, equation 4). The authors discuss cutoffs of 5 and 10 and question where to
  draw the line (Tomaschek et al., 2018, §4.2).
- The condition number is the ratio of the largest to the smallest singular value of the design matrix
  (Tomaschek et al., 2018, §4.3). Their thresholds of 15 and 30 refer to a matrix with the intercept included
  and each column scaled to unit length without centring (Tomaschek et al., 2018, §4.3).
- In [additive models](gamms.md), concurvity occurs when other smooths approximate a smooth closely
  (Tomaschek et al., 2018, Appendix A).

## Choosing a response

- Dropping vocabulary from the [predictors](choosing_predictors.md) in the reading model changes
  the comparison (Vanhove, 2021, p. 7).
- If the corpus itself is of no interest, Tomaschek et al. (2018, §5.1) suggest choosing one frequency measure.
  A [principal component](multivariate.md) instead gives a slope for a combination of measures
  (Vanhove, 2021, pp. 8–9, “Averaging predictors”).
- Replacing A with the residuals from regressing A on B leaves the slope for A unchanged but assigns the shared
  variation in the outcome to B (Vanhove, 2021, Figure 8). Tomaschek et al. (2018, §5.1) advise against this
  procedure for reducing collinearity.
- For [prediction](prediction.md), Tomaschek et al. (2018, §6) found that a [random forest](random_forests.md)
  predicted vowel duration best among the four models they compared on the KIEL corpus.
- Ridge regression trades bias for lower variability across samples (Vanhove, 2021, p. 9).
  In Vanhove’s simulation the bias for the weaker predictor was away from zero at a correlation of .98
  (Vanhove, 2021, p. 9, Figure 10).

## Reporting

Interpret the estimate together with its uncertainty interval (Vanhove, 2021, p. 4). Spell out which variables
the comparison holds fixed (Vanhove, 2021, pp. 5–6). For their elastic net analysis, Tomaschek et al. (2018,
§5.4.3) advise against reporting p values.

## Sources

- Tomaschek, F., Hendrix, P., & Baayen, R. H. (2018). Strategies for addressing collinearity in multivariate linguistic
  data. Journal of Phonetics, 71, 249–267.
  [doi:10.1016/j.wocn.2018.09.004](https://doi.org/10.1016/j.wocn.2018.09.004).
- Vanhove, J. (2021). Collinearity isn't a disease that needs curing. Meta-Psychology, 5, MP.2020.2548.
  [doi:10.15626/MP.2021.2548](https://doi.org/10.15626/MP.2021.2548).
