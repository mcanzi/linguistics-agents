# Text measures

Read the texts closely when choosing a model and interpreting its results
(Grimmer & Stewart, 2013, §2.2). Validate the method on this collection,
even if it worked elsewhere (Grimmer & Stewart, 2013, §§2.3–2.4).

## Choosing a method

| Aim | Method | What to check | Source |
|---|---|---|---|
| Score a text using a word list | Dictionary | Do word scores fit usage in these texts? | Grimmer & Stewart (2013, §5.1) |
| Assign texts to known categories | Supervised classifier | Can it reproduce human labels on other texts? | Grimmer & Stewart (2013, §5.2.3) |
| Discover categories | Clustering or topic model | Do readers find the groups coherent and distinct? | Grimmer & Stewart (2013, §6.4.1) |
| Place authors on a scale | Scaling model | What does the scale measure? | Grimmer & Stewart (2013, §7.3) |

To compare word meanings, see [word vectors](word_vectors.md).

## From text to numbers

Classifying short answers may require more information or a large collection
(Grimmer & Stewart, 2013, §3). Keep the [original texts](data.md#raw-and-derived-data) and script the counts.

A bag of words records frequencies without word order. Compare plausible ways to prepare
texts for the research question (Grimmer & Stewart, 2013, §4).

- Word pairs can preserve names such as “White House” lost in separate counts
  (Grimmer & Stewart, 2013, §4).
- Lowercasing can turn “Trump” into “trump”, which one dictionary counts as positive
  (Chan et al., 2021, pp. 2–3).
- Removing frequent function words discards evidence used to identify authors by style
  (Grimmer & Stewart, 2013, §4.1).

## Measuring news sentiment with existing dictionaries

Chan et al. (2021, pp. 7–10) calculated 37 sentiment scores from eight dictionaries for
2,246,177 New York Times articles. Both positive and negative General Inquirer word counts
correlated with article length (r = .919 and .868 respectively, Chan et al., 2021, Table 1).

1. Match the dictionary to the concept and text type (Chan et al., 2021, best practice 1).
   Check for words that signal a topic such as war even in neutral prose
   (Chan et al., 2021, p. 17).
2. Validate the scores in the new domain and publish the results (Chan et al., 2021, best practice 2).
   For binary labels, compare the dictionary with human judgements (Grimmer & Stewart, 2013, §5.1).
3. Use a length-adjusted score when available (Chan et al., 2021, best practice 3).
   Check whether length still correlates with the score and whether it predicts the outcome
   (Chan et al., 2021, p. 19).
4. Avoid testing one hypothesis with several dictionaries (Chan et al., 2021, best practice 4).
   If you need several, document each use and label the analysis exploratory
   (Chan et al., 2021, p. 20).

## Classifying texts

For [training and validation](automatic_coding.md#before-using-the-codes) see
[van Atteveldt et al. (2021, p. 135)](automatic_coding.md#sources).
Report precision and recall by category
([van Atteveldt et al., 2021, pp. 127–128](automatic_coding.md#sources)).

Grimmer and Stewart (2013, §5.2.4 and Table 2) compared a random forest with people who
classified 300 statements about the use of force. The model labelled 170 statements
as restrained, the coders 147, with 111 in common (Grimmer & Stewart, 2013, Table 2).

| Quantity | Calculation from Table 2 |
|---|---|
| Precision | 111 / 170 = 65.3% |
| Recall | 111 / 147 = 75.5% |
| Share labelled restrained by the model | 170 / 300 = 56.7% |
| Share labelled restrained by people | 147 / 300 = 49.0% |

The 59 false positives and 36 missed cases raised the estimated share by 23 / 300,
or 7.7 percentage points. Such errors also affect a
[regression on the codes](automatic_coding.md#regression-with-automatic-codes).

## Topics and clusters

Vary the number of groups and assess coherence within groups and differences
between groups (Grimmer & Stewart, 2013, §6.3).
Try several random starts for k-means because they can lead to different
local minima (Grimmer & Stewart, 2013, §6.1.1).

- To name a topic, try reading 10 to 15 documents assigned to it
  (Grimmer & Stewart, 2013, §6.4.1).
- Ask readers to rate relatedness for document pairs and compare mean ratings within
  and across groups (Grimmer & Stewart, 2013, §6.4.1).

## Scales

An unsupervised scale can pick up style or tone when the intended dimension is political
ideology (Grimmer & Stewart, 2013, §7.3). For example, Wordfish separated German parties
by their platforms but barely distinguished the two parties in US senators’ press releases
(Grimmer & Stewart, 2013, Figure 7).

## Sources

- [van Atteveldt et al. (2021)](automatic_coding.md#sources)
- Grimmer, J., & Stewart, B. M. (2013). Text as data: The promise and pitfalls of automatic content analysis methods for
  political texts. Political Analysis, 21(3), 267–297.
  [doi:10.1093/pan/mps028](https://doi.org/10.1093/pan/mps028).
- Chan, C., Bajjalieh, J., Auvil, L., Wessler, H., Althaus, S. L., Welbers, K., van Atteveldt, W., & Jungblut, M. (2021).
  Four best practices for measuring news sentiment using ‘off-the-shelf’ dictionaries: A large-scale p-hacking
  experiment. Computational Communication Research, 3(1), 1–27.
  [doi:10.5117/CCR2021.1.001.CHAN](https://doi.org/10.5117/CCR2021.1.001.CHAN).
