# Missing data

Keep an explicit [row](tidy_tables.md) for a planned measurement that never took place
([Wickham, 2014, §2.2](tidy_tables.md#sources)). Record the reason for a missing value
in another column ([Broman & Woo, 2018, §2](spreadsheets.md#sources)).

| Kind of absence | Examples |
|---|---|
| The question does not apply | Age of acquisition of a second language for a speaker of one language |
| The event count is zero | A text without the word searched for |
| The person gave no answer | An omitted trial, a question left blank |
| The value was lost | A failed recording, an illegible page, a blink |
| The value was removed | An exclusion or a failed measurement, with the rule |
| The source is silent | A grammar that never mentions a feature |

See the guides on [pupil samples](pupil_preprocessing.md#from-samples-to-trials),
[skipped words](reading_measures.md#skips-and-data-loss), [counts](counts.md#preparing-the-table),
[features of languages](crosslinguistic_data.md) and [response accuracy](response_times.md#worked-example).

## Assumptions about missingness

| Mechanism | What the probability of loss depends on | Source |
|---|---|---|
| Missing completely at random (MCAR) | Neither observed nor missing values | Kang (2013, “Missing completely at random”) |
| Missing at random (MAR) | Once observed values are given, the probability of loss is independent of the missing values | Kang (2013, “Missing at random”) |
| Missing not at random (MNAR) | Even after conditioning on observed values, the probability of loss depends on missing values | Jakobsen et al. (2017, Background) |

The observed data alone cannot distinguish MAR from MNAR (Jakobsen et al., 2017, Background).
A nonsignificant result on Little’s test leaves room for doubt about MCAR
(Jakobsen et al., 2017, “Is it valid to ignore missing data?”).

## Choosing an analysis

- A pilot can reveal sources of loss before the main study (Kang, 2013, “Techniques for Handling
  the Missing Data”).
- If only the outcome has missing values and no variable outside the model predicts them or their loss,
  the complete cases can serve for the primary analysis (Jakobsen et al., 2017, “Reasons why statistical methods
  should not be used to handle missing data”, point b). Imputation then adds no information and can increase
  the standard errors (Jakobsen et al., 2017, point b).
- Restricting the analysis to complete cases costs power even under MCAR (Jakobsen et al., 2017,
  “Complete case analysis”). Replacing missing values with the mean can understate uncertainty
  (Kang, 2013, “Mean substitution”).
- Under MAR, multiple imputation or full information maximum likelihood can yield unbiased estimates
  (Jakobsen et al., 2017, Background). Examine how the conclusions change under departures from
  MAR (Kang, 2013, “Sensitivity analysis”).

## Multiple imputation

Generate several sets of plausible values for the missing entries, analyse each completed dataset
and pool the results (Jakobsen et al., 2017, “When and how to use multiple imputations”).

- Make the imputation model compatible with the analysis, including transformations and interactions
  (Jakobsen et al., 2017, p. 5). Account for the grouping structure of a
  [mixed model](mixed_models.md) when imputing values (Jakobsen et al., 2017, “When mixed-effect methods are used”).
- Include variables that help explain the loss (Kang, 2013, Recommendations).
- In their trial guidance, Jakobsen et al. (2017, “Imputation step”) suggest at least 50 completed
  datasets to reduce sampling variation from imputation. Specify a random seed in the plan
  (Jakobsen et al., 2017, p. 6). Give the analysis of available cases alongside the primary analysis
  (Jakobsen et al., 2017, “Sensitivity analyses”).

## Worked example

Suppose two conditions each have 20 trials with binary answers and some answers were lost.

| Condition | Correct among saved answers | All lost answers wrong | All lost answers correct |
|---|---:|---:|---:|
| First | 15 / 18 | 15 / 20 | 17 / 20 |
| Second | 12 / 14 | 12 / 20 | 18 / 20 |

### Checks and reporting

The second condition has the higher proportion among saved answers. Counting every lost answer as wrong reverses the
order. The two extreme columns give bounds for each condition. To bound the difference, combine
opposite extremes (Jakobsen et al., 2017, “Is it valid to ignore missing data?”). For the second
condition minus the first, the lower bound is 12/20 − 17/20 = −0.25 and the upper bound is
18/20 − 15/20 = 0.15, or −25 and +15 percentage points.

## Reporting

A flow chart can show the loss of whole units and a table can give missing values by variable
([Huebner et al., 2020, Table 5, point 5](cleaning.md#sources)).
Plan [sensitivity analyses](analysis_choices.md#sensitivity-to-analysis-choices) and assess the influence
of missingness separately for each affected variable (Jakobsen et al., 2017, “Sensitivity analyses”).

## Sources

- Jakobsen, J. C., Gluud, C., Wetterslev, J., & Winkel, P. (2017). When and how should multiple imputation be used for
  handling missing data in randomised clinical trials: A practical guide with flowcharts. BMC Medical Research
  Methodology, 17, 162. [doi:10.1186/s12874-017-0442-1](https://doi.org/10.1186/s12874-017-0442-1).
- Kang, H. (2013). The prevention and handling of the missing data. Korean Journal of Anesthesiology, 64(5), 402–406.
  [doi:10.4097/kjae.2013.64.5.402](https://doi.org/10.4097/kjae.2013.64.5.402)
- [Broman & Woo (2018)](spreadsheets.md#sources) on recording reasons.
- [Huebner et al. (2020)](cleaning.md#sources) on reporting missing data.
- [Wickham (2014)](tidy_tables.md#sources) on planned measurements.
