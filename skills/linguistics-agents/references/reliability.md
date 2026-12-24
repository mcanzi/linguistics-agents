# Reliability of scores

In classical test theory, reliability is the share of the observed score variance
attributable to true scores (McNeish, 2018, “Basics of Reliability”). Validity concerns
whether the scale measures the intended concept (McNeish, 2018, introduction).

Estimate reliability in the study sample, since a value from a manual or another study
may not apply (Parsons et al., 2019, manuscript pp. 5–6). Use the same exclusions as
in the analysis and estimate reliability separately for each group analysed
(Parsons et al., 2019, manuscript pp. 19–20). For a difference score, assess the difference
itself (Parsons et al., 2019, manuscript p. 19).

## Questionnaires

- Before interpreting Cronbach’s alpha, check whether a single [factor](multivariate.md)
  fits the items (McNeish, 2018, Assumption 4). Different dimensions can yield a high alpha
  (McNeish, 2018, Assumption 4).
- When calculating alpha or omega total for a sum score, reverse the items keyed in the
  opposite direction (McNeish, 2018, Table 4 note and Appendix, “Reverse Scoring”).
- With uncorrelated errors, alpha can underestimate reliability when the items have
  unequal factor loadings (McNeish, 2018, Assumption 1). For a sum of equally weighted
  items, omega total allows the loadings to differ (McNeish, 2018, “Omega and Composite
  Reliability”). Positive error covariances can inflate both alpha and the version of
  omega total that assumes uncorrelated errors (McNeish, 2018, Assumption 3 and equations 2–3).
- For [ordered responses](ratings.md), McNeish (2018, Assumption 2) discusses polychoric
  correlations when the categories reflect thresholds on an underlying normal variable.
- Check which version of omega the software computes (McNeish, 2018, “Omega and Composite
  Reliability”). For the same agreeableness items and the Pearson covariance matrix, McNeish
  (2018, Table 4) obtained .71 for omega total and .77 for Revelle’s omega total.

## Tasks with many trials

A task can yield a consistent difference between conditions yet rank people poorly if
they differ little in the size of that effect (Parsons et al., 2019, manuscript p. 17).

Parsons et al. (2019, manuscript p. 22) used the difference between mean [response times](response_times.md)
on incongruent and congruent Stroop trials. Their procedure estimates internal consistency
within each session (Parsons et al., 2019, manuscript Figure 3).

1. Split the trials at random into halves, compute the score in each half and correlate
   the two sets of scores across participants (Parsons et al., 2019, manuscript pp. 23–25).
2. The Spearman–Brown correction for halving the test is 2r / (1 + r), where r is the
   correlation between halves (Parsons et al., 2019, manuscript equation 4).
3. Average estimates over repeated splits because a single odd and even division can
   give unstable results (Parsons et al., 2019, manuscript p. 24).
   The authors recommend at least 5,000 splits (Parsons et al., 2019, manuscript p. 25).

For the first session, Parsons et al. (2019, manuscript pp. 25–26) report .45 before
correction and .61 after correction across 5,000 splits.

## Repeated sessions

Consider how much the measured trait or state could change over the interval
(Parsons et al., 2019, manuscript pp. 26–27). A constant improvement across people
leaves consistency unchanged but reduces absolute agreement (Parsons et al., 2019,
manuscript p. 29). Parsons et al. (2019, manuscript p. 31) suggest reporting both
[intraclass correlations](intraclass_correlation.md). For agreement between coders,
see [agreement](agreement.md).

## Comparing correlations

Under Spearman’s attenuation formula, a true correlation of .50 and reliabilities of
.90 for both measures give an expected correlation of .50 × √(.90 × .90) = .45
(Parsons et al., 2019, manuscript equation 3). Account for the smaller observable
correlation when planning [sample size](power.md) (Parsons et al., 2019, manuscript Figure 2).
Differences in reliability can also contribute to differences in observed correlations
between groups (Parsons et al., 2019, manuscript p. 13).

## Reporting

Describe the subsets and method, including the number of random splits where applicable
(Parsons et al., 2019, manuscript p. 21). Give confidence intervals and omit tests against
zero (Parsons et al., 2019, manuscript p. 20). Compare estimates with those for similar
measures across samples when available (Parsons et al., 2019, manuscript p. 32).
If you know of no suitable way to estimate reliability, say so (Parsons et al., 2019,
manuscript p. 18).

## Sources

- McNeish, D. (2018). Thanks coefficient alpha, we'll take it from here. Psychological Methods, 23(3), 412–433.
  [doi:10.1037/met0000144](https://doi.org/10.1037/met0000144).
- Parsons, S., Kruijt, A.-W., & Fox, E. (2019). Psychological science needs a standard practice of reporting the
  reliability of cognitive-behavioral measurements. Advances in Methods and Practices in Psychological Science, 2(4),
  378–395. [doi:10.1177/2515245919879695](https://doi.org/10.1177/2515245919879695). Read as the
  [author manuscript](https://doi.org/10.31234/osf.io/6ka9z).
