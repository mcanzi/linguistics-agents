# Corpus studies

Start with the exact text collection the researcher can access. Ask which edition, subcorpora, time span,
genres and languages define the population. Record the release, retrieval date, licence and access instructions.
Keep restricted texts and concordances in the approved location. Ask which counts or short examples may leave it.

## From query to counts

1. Save the exact query and its engine version. Include case, punctuation, token boundaries, lemma and tag filters.
   For an online interface, record each setting and export date. Keep the original export under the access agreement.
2. Have the researcher approve positive examples and near misses before running the full search. Compare hits on a
   small independently labelled sample. Examine both spurious hits and relevant passages the query missed.
3. Identify each hit by corpus version, document and token offset. Decide how to treat overlapping hits, repeated
   quotations, duplicate documents and speakers in several files. Keep the counts before and after each rule.
4. Save the sampling frame, stratification, seed and sampled IDs where permitted. Keep documents from the same
   speaker together when a split is meant to test performance on new speakers.

## Denominators

Ask what could have counted as an observation. For a variant choice, count all eligible contexts for either
variant. For a rate per million tokens, divide by the number of eligible tokens in the same subset and multiply
by one million. Save the numerator and denominator alongside each rate. If eligible tokens exist but none match, the rate is zero.
If there are no eligible tokens, report the rate as undefined.

Use [annotation.md](annotation.md) for coding and [multilingual.md](multilingual.md) for script and language choices.

## Dispersion and lexical association

For a single expression, compare how many documents contain it and how much each contributes.
Ten hits in one interview and one hit in each of ten interviews yield the same total. Keep the
amount of eligible material in each interview with the count. If several interviews come from
one speaker, specify whether the intended generalisation concerns speakers or interviews.

For pairs, distinguish a count within a window from the distance to the nearest occurrence.
Washtell (2009, sections 2 to 4) compared windows on the Brown Corpus. A narrow window misses
distant pairs. A wide one can obscure adjacency. The nearest neighbour method uses the distance
to the closest occurrence of the other word.

- Give the number of tokens on each side, direction, boundary rules and whether removed words
  still count towards distance. Test a pair at the boundary and one across a document break.
- Report both marginal counts, the pair count and the association formula. A directional
  question about what follows a cue needs the cue as denominator. Reversing the cue changes
  the question. Pointwise mutual information for symmetric co-occurrence has no such direction.
- Compare coverage as well as rankings when varying the span. Washtell's correlations included
  only pairs with evidence under both methods. State what happened to pairs with no observations.

## Sources

- Washtell, J. (2009). Co-dispersion: A windowless approach to lexical association.
  Proceedings of the 12th Conference of the European Chapter of the ACL, 861–869.
  [ACL Anthology E09-1098](https://aclanthology.org/E09-1098.pdf)
