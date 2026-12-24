# Automatic coding

Validate a text classifier on the task and material of the study, even if it worked on another
collection (van Atteveldt et al., 2021, pp. 134–135). For other tasks see
[forced alignment](forced_alignment.md#validating-boundaries),
[automatic transcripts](transcripts.md#automatic-transcripts) and
[tokenisers](multilingual.md#comparing-tokenisers).

## Before using the codes

1. Define the concept and how people will recognise it in a text (van Atteveldt et al., 2021, p. 135,
   step 1). Try the [coding manual](annotation.md#coding-manual) on a sample that includes difficult
   cases ([Klie et al., 2024, §3.1](annotation.md#sources)).
2. Have at least two people code a validation sample and revise the instructions if agreement is too
   low (van Atteveldt et al., 2021, p. 135, step 2). Report [agreement](agreement.md) on the
   independent judgements before resolving disagreements
   ([Klie et al., 2024, §3.1, Figure 2 and §6](annotation.md#sources)).
3. For an existing dictionary, compare its labels with the reference labels (van Atteveldt et al.,
   2021, p. 135, step 3). If developing a dictionary, use separate texts to choose words and tune
   thresholds (van Atteveldt et al., 2021, p. 135, step 4).
4. For a classifier trained on labelled texts, choose settings by [cross-validation](prediction.md)
   within the training set and test the final model against the reference labels
   (van Atteveldt et al., 2021, p. 135, step 6).

For a text classifier, draw a simple or stratified random sample of documents for training
([Grimmer & Stewart, 2013, §5.2.1](text_measures.md#sources)).

For a [language model](llm_evaluation.md), have people and the model code the same representative
sample ([Törnberg, 2024, §3](llms.md#sources)). Compare agreement between people with agreement
between people and the model ([Törnberg, 2024, §6](llms.md#sources)).

## Testing a program against people

Suppose two people agree on 90 of 100 labels. A program that reproduces the first person’s labels exactly
agrees with that person on all 100. Its agreement with the second person is 90%.

If 62% of units have the same label, a program that always gives this label is right 62% of the time.
It misses every instance of the other labels. For a breakdown by label see
[classifying texts](text_measures.md#classifying-texts).

For language models, inspect errors within the groups of interest
([Törnberg, 2024, §6](llms.md#sources)). A model that mislabels 30% of the texts
in a group that accounts for 10% of the data and gets every other text right has an overall error rate of
3% ([Törnberg, 2024, §6](llms.md#sources)).

## Regression with automatic codes

Errors in automatic codes can bias a regression in either direction, even when accuracy is high
(TeBlunthuis et al., 2024, “Why transparency about misclassification is not enough”).
In one example a classifier of toxic comments was right 92% of the time. With its labels as the outcome,
comments with more likes seemed slightly less toxic, a relation not detectable with human labels
(TeBlunthuis et al., 2024, Figure 1b and accompanying text).

- Analyse the texts coded by people first. If they answer the question, the program is unnecessary
  (TeBlunthuis et al., 2024, step 1).
- On these texts, test whether the program’s errors depend on other variables in the model
  (TeBlunthuis et al., 2024, step 2).
- Correct the estimates with the human codes and report them with and without the correction
  (TeBlunthuis et al., 2024, steps 3–4). The authors compare several methods in simulations where
  people make no errors (TeBlunthuis et al., 2024, Table 1 and “Conclusion, limitations, and future directions”).

## People and programs

Van Atteveldt et al. (2021, p. 125) coded 300 Dutch economic news headlines and excluded 11 they still
found ambiguous after discussion. On the others, majority votes from three trained students matched 88% of the reference
labels, compared with 77% for votes from three crowd workers, 63% for a convolutional neural network
and at most 50% for the dictionaries (van Atteveldt et al., 2021, Table 2).

How much material does a high accuracy figure cover? On the 20% of headlines for which the network
was most confident, accuracy was about 84% (van Atteveldt et al., 2021, Figure 1). One option is
to have people code the less certain cases (van Atteveldt et al., 2021, p. 130).

## Sources

- van Atteveldt, W., van der Velden, M. A. C. G., & Boukes, M. (2021). The validity of sentiment analysis: Comparing
  manual annotation, crowd-coding, dictionary approaches, and machine learning algorithms. Communication Methods and
  Measures, 15(2), 121–140. [doi:10.1080/19312458.2020.1869198](https://doi.org/10.1080/19312458.2020.1869198).
- TeBlunthuis, N., Hase, V., & Chan, C.-H. (2024). Misclassification in automated content analysis causes bias in
  regression. Can we fix it? Yes we can! Communication Methods and Measures, 18(3), 278–299.
  [doi:10.1080/19312458.2023.2293713](https://doi.org/10.1080/19312458.2023.2293713). Read as the
  [accepted manuscript](https://arxiv.org/pdf/2307.06483v2).
- [Törnberg (2024)](llms.md#sources) on comparing human and model judgements.
- [Klie et al. (2024)](annotation.md#sources) on manuals and agreement between people.
- [Grimmer & Stewart (2013)](text_measures.md#sources) on training a text classifier.
