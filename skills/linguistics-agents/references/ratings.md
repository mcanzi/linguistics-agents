# Ratings and judgements

For a [tidy table](tidy_tables.md) of responses, give each response its own row
([Wickham, 2014, §2.3](tidy_tables.md#sources)). Example columns are participant, item,
list, trial number and response. Define the codes in the [data dictionary](data_dictionary.md)
([Broman & Woo, 2018, §8](spreadsheets.md#sources)).

## Acceptability

| Question | Task |
|---|---|
| Which sentence sounds better? | Ask participants to choose one of the two (Sprouse & Almeida, 2017, §5.2). |
| Is the sentence acceptable? | Ask for a yes or no judgement (Sprouse & Almeida, 2017, §5.2). |
| Does the size of one contrast depend on another factor? | Collect a graded rating for each sentence (Marty et al., 2020, §2.2). |

For the first two tasks, Sprouse and Almeida (2017, §5.2) suggest
[logistic regression](glmm.md). For ordered ratings, an
[ordinal model](ordinal_models.md) allows the distances between adjacent categories to vary
([Veríssimo, 2021, Figure 3](ordinal_models.md#sources)).

Use several pairs for each contrast to reduce the influence of particular word choices
(Langsford et al., 2018, §§3.3.1 and 4). Choices within fixed pairs give no common scale
for comparing sentences across pairs (Langsford et al., 2018, §2.2.4).
Langsford et al. (2018, §2.2.5) used a Thurstone model to put sentences on a common scale
from choices between randomly paired sentences. The model assumes transitive preferences
(Langsford et al., 2018, §2.2.5). Its estimates agreed closely with those from Likert
ratings (Langsford et al., 2018, §4).

## Presentation

Marty et al. (2020, §3.1) varied the order of the two sentences across lists.
When participants rated both sentences together, standardised differences tended to be
larger than when they rated them separately (Marty et al., 2020, Figure 5).
With yes or no responses, showing both sentences together could prompt participants to
give different answers where they would otherwise give the same one (Marty et al., 2020, §5.1).

## Truth value judgements

State which responses will count as evidence for an inference in the
[preregistration](preregistration.md#registering-a-study)
([Willroth & Atherton, 2024, introduction](preregistration.md#sources)).
Both the options offered and the rule for grouping them can change the estimated rate of
scalar implicatures (Jasbi et al., 2019, §3.1).

For example, participants judged a description with “or” when both animals were on the card
(Jasbi et al., 2019, §2.1.2). With four options, the estimated rate was 6% if only “wrong”
counted and 61% if “kinda wrong” and “kinda right” also counted (Jasbi et al., 2019, §2.2.1
and Figure 8). Jasbi et al. (2019, Figure 6) show the share of each response for control
and critical trials separately.

## Worked example

Does a mean of 4 on a seven-point scale describe a sentence of middling acceptability? Take ten constructed ratings
of each of two sentences.

| Sentence | Ratings | Mean | Ratings of 6 or 7 |
|---|---|---:|---:|
| A | 3, 3, 4, 4, 4, 4, 4, 4, 5, 5 | 4 | 0 / 10 |
| B | 1, 1, 1, 1, 1, 7, 7, 7, 7, 7 | 4 | 5 / 10 |

For an example of a [model check](ordinal_models.md#acceptability-judgements), compare the
observed and predicted frequencies of each rating
([Veríssimo, 2021, Figure 2](ordinal_models.md#sources)).

See also [self-rated proficiency](ordinal_models.md#self-rated-proficiency) and
[reliability of questionnaire scores](reliability.md).

## Sources

- [Wickham (2014)](tidy_tables.md#sources)
- [Broman & Woo (2018)](spreadsheets.md#sources)
- [Veríssimo (2021)](ordinal_models.md#sources)
- [Willroth & Atherton (2024)](preregistration.md#sources)
- Jasbi, M., Waldon, B., & Degen, J. (2019). Linking hypothesis and number of response options modulate inferred
  scalar implicature rate. Frontiers in Psychology, 10, 189.
  [doi:10.3389/fpsyg.2019.00189](https://doi.org/10.3389/fpsyg.2019.00189)
- Langsford, S., Perfors, A., Hendrickson, A. T., Kennedy, L. A., & Navarro, D. J. (2018). Quantifying sentence
  acceptability measures: Reliability, bias, and variability. Glossa: A Journal of General Linguistics, 3(1), 37.
  [doi:10.5334/gjgl.396](https://doi.org/10.5334/gjgl.396)
- Marty, P., Chemla, E., & Sprouse, J. (2020). The effect of three basic task features on the sensitivity
  of acceptability judgment tasks. Glossa: A Journal of General Linguistics, 5(1), 72.
  [doi:10.5334/gjgl.980](https://doi.org/10.5334/gjgl.980)
- Sprouse, J., & Almeida, D. (2017). Design sensitivity and statistical power in acceptability judgment
  experiments. Glossa: A Journal of General Linguistics, 2(1), 14.
  [doi:10.5334/gjgl.236](https://doi.org/10.5334/gjgl.236)
