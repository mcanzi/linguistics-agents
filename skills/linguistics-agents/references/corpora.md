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
