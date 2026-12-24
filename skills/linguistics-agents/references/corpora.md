# Corpus studies

Define the population and check that the sample covers the kinds of texts it should represent
([Hashimoto & Nelson, 2024, §6.1](corpus_design.md#sources)). A rare feature may need a larger sample
than a frequent one ([Hashimoto & Nelson, 2024, §2.2](corpus_design.md#sources)).
See [corpus design](corpus_design.md) and its [reporting checklist](corpus_design.md#reporting).

## From query to counts

1. If the corpus stays on a server, record exactly how to retrieve the data, including the query and the
   release or retrieval date ([Wilson et al., 2017, 1a](project.md#sources)).
   For example, a search for a word form and a search for its lemma are different queries.
2. Give each record a unique identifier ([Wilson et al., 2017, 1f](project.md#sources)).
   For a token this could be the corpus edition, document ID and offset together. See
   [normalisation and offsets](multilingual.md#normalisation-and-offsets).
3. Record the steps from the raw export to the analysis table ([Wilson et al., 2017, 1e](project.md#sources)).
   See [cleaning](cleaning.md) and the [coding manual](annotation.md#coding-manual).

Precision is the share of hits that are relevant. Recall is the share of relevant cases that the query finds.
Suppose a passage contains 12 relevant cases. A query returns 10 hits, of which eight are relevant. Precision
is 8/10 and recall is 8/12. The list of hits alone omits the four missed cases.

## Denominators

To study a choice between A and B, count both variants in all contexts where either could occur
([Smith & Waters, 2019, §3.3.2 and note 9](corpus_design.md#sources)). The share of A in those
contexts is A / (A + B). The rate per million words is the count of A divided by the word count
in the same subset and multiplied by one million. A positive denominator and a count of zero give a rate of zero.
A zero denominator leaves the rate undefined. See [models for counts](counts.md). To
describe how evenly an item is spread, see [dispersion](dispersion.md), and for pairs of words
[association](association.md).

## Variants and exclusions

Suppose a speaker uses A 14 times and B 30 times. Four of the A tokens occur where B is impossible.
The share of A among all tokens is 14/44. Among contexts where either variant is possible it is 10/40.

If two of the 30 B tokens are disputed, excluding them gives 10/38. Counting both as A gives 12/40.
For comparisons between coders see [independent passes](annotation.md#independent-passes).

## Worked example

How frequent is a variant? Suppose a corpus contains 10,000 words and 40 contexts where either variant could occur.
The target occurs 10 times, all in those contexts.

| Question | Calculation |
|---|---|
| How often would a reader encounter the target? | 10 / 10,000 × 1,000,000 = 1,000 occurrences per million words |
| How often do writers choose it when both variants are possible? | 10 / 40 = 25% of eligible contexts |

### Checks and reporting

In this example, a genre containing words but no eligible contexts contributes zero eligible A tokens.
The rate of eligible A tokens per million words is zero and their share of eligible contexts is undefined.

### Rates per speaker

Which group uses a variant more often? Suppose three speakers of each group were recorded and one of them spoke for much
longer than the others.

| Group | Variant / eligible tokens for each speaker | All tokens pooled | Mean of the speakers' rates |
|---|---|---:|---:|
| A | 90 / 100, 6 / 20, 8 / 20 | 104 / 140 ≈ 74.3% | 53.3% |
| B | 12 / 20, 13 / 20, 11 / 20 | 36 / 60 = 60% | 60% |

Pooling gives the first speaker in group A 100/140 of the weight. Averaging the three rates gives that speaker
one third. For repeated observations from each speaker see [participants and items](glmm.md#participants-and-items).

## Sources

- [Smith & Waters (2019)](corpus_design.md#sources) on competing variants.
- [Wilson et al. (2017)](project.md#sources) on retrieval, identifiers and processing steps.
- [Hashimoto & Nelson (2024)](corpus_design.md#sources) on describing the corpus.
