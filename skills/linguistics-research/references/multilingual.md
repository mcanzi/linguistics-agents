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
