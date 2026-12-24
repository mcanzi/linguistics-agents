# Dispersion

How widely does a word occur, and how even are its rates across texts?
Choose the question that fits the aim of the study
(Sönning & Egbert, 2026, §6). For the underlying [query](corpora.md#from-query-to-counts)
and [count models](counts.md) see the separate guides.

## Measuring the spread

Choose a unit such as a text, speaker or genre (Sönning & Egbert, 2026, §2.2).
For texts, make one row per text with its word count and number of hits, including zeros
(Sönning & Egbert, 2026, Table 2).

- Text dispersion is the proportion of texts with at least one hit (Sönning & Egbert, 2026, §2.1).
- Measures of evenness, such as deviation of proportions, describe how balanced the rates are
  across texts (Sönning & Egbert, 2026, §1 and Table 1).

Suppose four texts of equal length contain 4, 4, 4 and 4 hits. A second word occurs 13, 1, 1 and
1 times. Each word has 16 hits and occurs in all four texts, but only the first has equal rates.

In the British National Corpus, fast food occurred only a little more often than fast bowler
but appeared in over twice as many files ([Gries, 2022, §2.2](association.md#sources)).

## Comparing scores

Sönning and Egbert (2026, Table 3) simulated rates of 100, 1,000 and 10,000 occurrences per
million words. They reversed two scales, including deviation of proportions, so that higher
scores indicated greater dispersion (Sönning & Egbert, 2026, §2.1, note 1).

- All seven scores increased on average with frequency and mean text length in these simulations
  (Sönning & Egbert, 2026, Figure 10). At the lowest frequency, the scores distinguished levels
  of evenness less well (Sönning & Egbert, 2026, Figure 12).
- Across corpora, differences in average text length and in the distribution of lengths can
  distort the comparison (Sönning & Egbert, 2026, §6).
- Sönning and Egbert (2026, §6) advise against Juilland’s D and Carroll’s D₂ because both
  varied with the number of texts.

## Sources

- Sönning, L., & Egbert, J. (2026). Sensitivity of dispersion measures to distributional patterns and corpus design.
  International Journal of Corpus Linguistics, 31(3), 367–395.
  [doi:10.1075/ijcl.25008.son](https://doi.org/10.1075/ijcl.25008.son). Section and figure numbers refer to the
  [author manuscript](https://osf.io/rz8qn).
- [Gries (2022)](association.md#sources) on keeping frequency, association and dispersion apart.
