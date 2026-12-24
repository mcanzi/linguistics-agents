# Association between words

How often do two words occur together, and how strongly are they associated?
Gries (2022, §6) recommends keeping the pair count and the strength of association separate.
The same question arises for a word and a construction (Gries, 2022, §2.1.1) or a word and a
corpus in a keyword analysis (Gries, 2022, §2.1.2).

## Choosing a measure

Gries (2022, §2.2) examined nouns immediately following fast, quick, rapid or swift in the
British National Corpus. He used the log odds ratio as a measure of association
(Gries, 2022, §4.1).

| Measure | Result for these pairs | Source |
|---|---|---|
| Log odds ratio | Little relation to the log frequency of the pair | Gries, 2022, Table 4 |
| Pointwise mutual information (MI) | Closely tracked the log odds ratio | Gries, 2022, Figure 6 |
| Log likelihood ratio (G²) | Tracked pair frequency more closely than association | Gries, 2022, Figure 2 |
| t score | Varied almost entirely with pair frequency | Gries, 2022, Figures 4 and 5 |
| MI² and MI³ | More closely related to frequency than MI was | Gries, 2022, Figure 8 |
| Dice | More closely related to frequency than to association, with the reverse for log Dice | Gries, 2022, Figure 9 |

- Plot association against pair frequency to see where pairs with similar G² values differ
  (Gries, 2022, Figure 3).
- A fixed MI threshold such as 3 can mean different things for different pairs because the word
  frequencies constrain the highest possible MI (Gries, 2022, §5).
- Check [dispersion](dispersion.md) because occurrences can cluster in a few texts (Gries, 2022, §6).
- Several hits from one text can be [related](related_observations.md) even though a chi-squared
  test of the table assumes independence ([Winter & Grice, 2021, §§1 and 3.8](related_observations.md#sources)).

## Worked example

For two elements, count both together (`a`), the first alone (`b`), the second alone (`c`) and
neither (`d`) (Gries, 2022, Table 1). The following counts are Gries’s hypothetical example
(2022, §2.1.1). He adds 0.5 to each cell for the odds ratio (Gries, 2022, §2.1.1).

```r
pairs <- data.frame(a = 50, b = 350, c = 950, d = 9998650)
transform(
  pairs,
  log_odds = log((a + 0.5) * (d + 0.5) / ((b + 0.5) * (c + 0.5))),
  delta_p = a / (a + b) - c / (c + d)
)
```

The adjusted log odds ratio is 7.3236 (Gries, 2022, §2.1.1).
Here ΔP is the probability of the second element given the first minus its probability
without the first. With the first element as cue, ΔP is 0.1249, and with the second as cue
it is 0.0500 (Gries, 2022, §2.1.1).

## Windows and distance

For data retrieved from a server, record the [query](corpora.md#from-query-to-counts) needed
to repeat the search ([Wilson et al., 2017, 1a](project.md#sources)).
Describe the corpus and how its texts were sampled
([Hashimoto & Nelson, 2024, Table 2](corpus_design.md#sources)).

Suppose the text reads `A x B A B`. Counting each B immediately after an A gives one pair.
Counting each B one or two positions after an A gives two pairs.

For similarity in meaning between words that need not occur together, see [word vectors](word_vectors.md).

## Sources

- [Winter & Grice (2021)](related_observations.md#sources) on dependence within texts.
- Gries, S. Th. (2022). What do (some of) our association measures measure (most)? Association? Journal of Second
  Language Studies, 5(1), 1–33. [doi:10.1075/jsls.21028.gri](https://doi.org/10.1075/jsls.21028.gri)
- [Wilson et al. (2017)](project.md#sources) on recording searches.
- [Hashimoto & Nelson (2024)](corpus_design.md#sources) on reporting the sample.
