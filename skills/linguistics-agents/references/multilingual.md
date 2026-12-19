# Multilingual data

Preserve the original bytes, declared encoding and source identifiers. Decode a copy. Report invalid sequences
with counts and safe identifiers. Do not silently drop undecodable text.

Keep separate fields for source text, normalised text, transliteration and translation. Record language, variety,
script and the identifier scheme and release. Preserve the community's preferred names. Mark code switching at
the level needed for the question. Keep ambiguous and unknown language assignments explicit.

Ask which distinctions the research question needs. Record the Unicode normalisation form, case mapping,
tokeniser, segmentation unit and software versions. Test examples from every script, including combining marks,
punctuation and mixed writing directions. Report distinct strings that merge after each transformation.
Preserve boundaries when joining morphological glosses or aligning translations.

Keep offsets tied to the exact text version and unit used to compute them. When a transformation changes length,
save a mapping to source spans. Document the transliteration convention. If it is reversible, test whether converting
examples back restores the original text. Have a speaker review ambiguous cases and inspect the rendered manuscript for missing
glyphs and direction changes.

## Comparing tokenisers

For a model comparison, hold the evaluation texts and labels fixed. Compare sequence lengths,
vocabulary coverage and the segmentation of examples with clitics, negation or combining marks.
Check how much of each text remains under the same token limit. Report scores by language as
well as the aggregate and distinguish a shared vocabulary from separate vocabularies.

H and De Nardi (2026, sections 5 to 7) compared segmentation strategies for polarity detection
in short posts across five languages. Their tables 2 and 3 repeat the aggregate scores.
Use the study for its comparison design. The tables do not establish the size of the gain for
each language, and the task leaves open how the comparison transfers to other models.

## Sources

- H, M. K., & De Nardi, L. (2026). When multilingual evaluation assumptions fail: Tokenization
  effects across scripts. Proceedings of the Second Workshop on Language Models for Low-Resource
  Languages, 41–49. [doi:10.18653/v1/2026.loreslm-1.4](https://doi.org/10.18653/v1/2026.loreslm-1.4)
