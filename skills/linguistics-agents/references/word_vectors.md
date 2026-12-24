# Word vectors

Distributional models represent words by vectors, lists of numbers learned from their contexts
of use (Boleda, 2020, §1.1). Two words can have similar vectors even if they never occur
together (Günther et al., 2019, Figure 1).

## Uses

| Question | Measure |
|---|---|
| How related are two words in use? | Cosine similarity of their vectors (Boleda, 2020, §1.1) |
| What uses does the model capture? | The nearest neighbours of the word (Boleda, 2020, Table 1) |
| How predictable is the meaning of a derived word from its parts? | Similarity of its vector to one built from its stem and affix (Boleda, 2020, §4.3) |
| How plausible is a noun as the agent of a verb? | Similarity to the average vector of agents observed with that verb (Boleda, 2020, §4.1) |

## What similarity covers

A single vector for a word combines its uses in the corpus (Boleda, 2020, §3.1).
For example, the neighbours of “mouse” in Günther et al. (2019, Figure 3) include words
related to animals and to computers. Other models give each occurrence a vector that
depends on its context (Boleda, 2020, §3.2). See also [language models](llms.md).

Cosine similarity is symmetric. Human word associations can be stronger in one direction
than the other (Günther et al., 2019, p. 1017). In word2vec a property can be spread
across many dimensions, whereas in a topic model each dimension can correspond to
a topic (Günther et al., 2019, pp. 1014–1015).

## Choosing a model

For a model of human semantic memory, choose training material that reflects the speakers’
language experience (Günther et al., 2019, p. 1023). A single model for a population
can miss differences between speakers (Günther et al., 2019, p. 1023).
Test a claim about general semantic memory on several tasks, including tasks the model
was never trained on (Günther et al., 2019, p. 1024). In the studies reviewed by Günther et al. (2019,
p. 1024), word2vec generally outperformed traditional models on similarity judgements.
Topic models outperformed word2vec on free association (Günther et al., 2019, p. 1024).
The effects of context size and number of dimensions vary by task (Günther et al., 2019, p. 1024).

Vectors can reflect biases in the corpus (Boleda, 2020, §5).
For learning a vector from observed uses, Boleda (2020, §5) suggests a minimum of
20 to 50 occurrences per expression as a rule of thumb. Models such as fastText can
construct a vector for an unseen word from letter sequences (Günther et al., 2019, p. 1019).

## Worked example

The rows below use the coordinates in the table in Boleda (2020, Figure 1).
Each row needs a unique word label and a finite, positive vector length for this code.

```r
vectors <- rbind(
  student = c(0.43679, 1.93841),
  postdoc = c(0.71038, 1.76058),
  wealth = c(1.77337, 0.00012)
)

neighbours <- function(word, vectors, n = 5) {
  words <- rownames(vectors)
  lengths <- sqrt(rowSums(vectors^2))
  stopifnot(word %in% words, !anyNA(words), !anyDuplicated(words),
            all(is.finite(lengths) & lengths > 0))
  unit <- vectors / lengths
  similarity <- drop(unit %*% unit[word, ])
  head(sort(similarity[words != word], decreasing = TRUE), n)
}

round(neighbours("postdoc", vectors), 2)
```

The cosines are .99 for student and .37 for wealth (Boleda, 2020, Figure 1).
A cosine of zero means two nonzero vectors are perpendicular.

## Comparing periods or groups

A rotation can change every coordinate while leaving all cosine similarities within a model
unchanged. For example, rotating (1, 0) and (1, 1) by 90 degrees gives (0, 1) and (−1, 1).
The cosine is 1/√2 in both pairs, but the cosine between the two versions of the first word is 0.
A comparison of that word’s neighbours within each period’s model is unaffected by this rotation.

For the composition of each corpus, describe the period and the registers or genres included
([Hashimoto & Nelson, 2024, Table 2](corpus_design.md#sources)). Check which groups of speakers
each period covers ([Smith & Waters, 2019, §3.2.2](corpus_design.md#sources)).

To investigate a possible change in meaning, compare the nearest neighbours across periods
(Boleda, 2020, §2.2). For a specific hypothesis, track similarities to words associated with
the old and new senses, as with “cell” compared to “dungeon” and “phone” (Boleda, 2020, §2.1).
Changes in genre or topic can also shift similarity scores (Boleda, 2020, §2.2).

## Sources

- Boleda, G. (2020). Distributional semantics and linguistic theory. Annual Review of Linguistics, 6, 213–234.
  [doi:10.1146/annurev-linguistics-011619-030303](https://doi.org/10.1146/annurev-linguistics-011619-030303).
  Read as the [author manuscript](https://arxiv.org/abs/1905.01896).
- Günther, F., Rinaldi, L., & Marelli, M. (2019). Vector-space models of semantic representation from a cognitive
  perspective: A discussion of common misconceptions. Perspectives on Psychological Science, 14(6), 1006–1033.
  [doi:10.1177/1745691619861372](https://doi.org/10.1177/1745691619861372).
  [Author manuscript](https://boa.unimib.it/handle/10281/261023).
- [Hashimoto & Nelson (2024)](corpus_design.md#sources) on describing the corpora.
- [Smith & Waters (2019)](corpus_design.md#sources) on sampling speakers across periods.
