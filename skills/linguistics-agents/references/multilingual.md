# Multilingual data

Keep the original data unchanged ([Wilson et al., 2017, 1a](project.md#sources)).
For analysis, put each variable in its own column ([Wilson et al., 2017, 1d](project.md#sources)).
For example, one row per utterance could have separate columns for the original text, its
normalised form, a transliteration and a translation.
Record how each derived field was produced ([Wilson et al., 2017, 1e](project.md#sources)).

## Language labels

For comparisons across languages, link varieties to suitable identifiers such as Glottocodes
where available ([Forkel et al., 2018, Table 2 and Reference catalogues](crosslinguistic_data.md#sources)).
See [feature tables](crosslinguistic_data.md) and [glossed examples](glossing.md).

Suppose an utterance has four words labelled A, A, B and A. A single label of ‘mixed’ for the
utterance would preserve the presence of two languages but lose the position of both switches.

- Define the labels and give examples of ambiguous cases in the [coding manual](annotation.md#coding-manual)
  ([Törnberg, 2024, §4](llms.md#sources)).
- Keep individual judgements alongside the final labels so that disagreements remain visible
  ([Klie et al., 2024, §3.5](annotation.md#sources)).
- Inspect disagreements before excluding cases, since filtering can narrow the range of examples
  ([Klie et al., 2024, §3.4](annotation.md#sources)).

## Normalisation and offsets

For data exchange, use UTF-8 text or formats with full UTF-8 support
([Forkel et al., 2018, Table 2](crosslinguistic_data.md#sources)).
Unicode normalisation concerns which sequences of code points count as equivalent
([Unicode Standard Annex 15, §1.1](https://www.unicode.org/reports/tr15/)).

NFC and NFD preserve distinctions that compatibility forms can erase
([Unicode Standard Annex 15, §§1.1–1.2](https://www.unicode.org/reports/tr15/)).
For instance, NFKC maps the superscript `²` to `2`, whereas NFC leaves it unchanged
([Unicode Standard Annex 15, Figure 2 and Table 1](https://www.unicode.org/reports/tr15/)).

## Worked example

Can an annotation on a normalised string be applied to the source? Consider two representations of the same word.
Count Unicode code points from zero and exclude the end position from each span.

| Text representation | Span of the final vowel |
|---|---|
| `café` with precomposed `é` (U+00E9) | [3, 4) |
| `cafe` followed by a combining acute accent (U+0301) | [3, 5) |

### Checks and reporting

The span [3, 4) in the second string returns the letter without the accent. Normalising [3, 5)
to NFC gives `é`. Removing the accent altogether would merge `café` and `cafe`.

## Comparing tokenisers

Suppose two tokenisers split the same four words into the following numbers of pieces.

| Tokeniser | Pieces per word | Mean | Share of words split |
|---|---|---|---|
| A | 1, 1, 1, 5 | 8 / 4 = 2 | 1 / 4 |
| B | 2, 2, 2, 2 | 8 / 4 = 2 | 4 / 4 |

Both return eight pieces. With a limit of six pieces and no extra tokens, A retains three of
the five pieces of the last word and B omits it entirely. For [language model annotation](llm_evaluation.md), check
performance separately for languages where it may differ ([Törnberg, 2024, §6](llms.md#sources)).
See also [text measures](text_measures.md).

## Sources

- [Wilson et al. (2017)](project.md#sources) on raw and derived data.
- [Forkel et al. (2018)](crosslinguistic_data.md#sources) on encoding and identifiers.
- [Klie et al. (2024)](annotation.md#sources) on keeping individual judgements.
- [Törnberg (2024)](llms.md#sources) on text annotation across languages.
