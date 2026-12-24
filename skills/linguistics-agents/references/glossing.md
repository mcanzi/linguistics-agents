# Glossed examples

For a cited example, identify the source precisely enough to find the passage, such as a page,
corpus line or recording with start and end times (Berez-Kroeker et al., 2018, §2).
Consider the speaker’s privacy when giving that detail (Berez-Kroeker et al., 2018, note 6).
For introspective examples, say whether the judgements are your own or someone else’s
(Berez-Kroeker et al., 2018, §4.2). See [citing data](data_citation.md).

## Notation

The [Leipzig Glossing Rules](#glossing-conventions) describe notation for published examples.
Their preamble treats the gloss as an analysis that can change when an example is cited.

| Convention | Example or detail | Leipzig rule |
|---|---|---|
| Align the left edges of each word and its gloss | See the Lezgian example below | 1 |
| Match morpheme boundaries on both lines | Hyphen for an affix, equals sign for a clitic | 2 |
| Use capitals for grammatical labels | `PST`, `PL`, usually in small capitals | 3 |
| Separate several gloss elements for one morpheme with periods | `come.out-INF` | 4 |
| Join person and number in that order | `1PL` | 5 |
| Mark a category with no overt counterpart in square brackets or add a zero to the form | `boy[NOM.SG]` or `puer-Ø` with `boy-NOM.SG` | 6 |
| Put an inherent, unexpressed category in parentheses | `tree(G4)` for a noun of gender 4 | 7 |
| Repeat the gloss for both parts of a split element or give one part a special label | `PTCP-see-PTCP` or `PTCP-see-CIRC` | 8 |
| Put an infix and its gloss in angle brackets | `b<um>ili`, `<ACTFOC>buy` | 9 |
| Join a reduplicated part to its stem with a tilde | `bi~bili`, `IPFV~buy` | 10 |

The Leipzig Glossing Rules (example 2) illustrate matching boundaries with Lezgian from
Haspelmath (1993, p. 207).

```
Gila abur-u-n     ferma hamišaluǧ güǧüna amuq'-da-č.
now  they-OBL-GEN farm  forever   behind stay-FUT-NEG
'Now their farm will not stay behind forever.'
```

See the [R check for matching hyphens](transcripts.md#glosses).

## Marking without a separate piece

For a category expressed by a sound change, optional Leipzig rule 4D uses a backslash.
For instance, German `Väter-n` is glossed `father\PL-DAT.PL` (Leipzig example 16).

## Consistent glosses

- Keep the source data unchanged ([Wilson et al., 2017, 1a](project.md#sources)).
  Document any recoding of labels ([Wilson et al., 2017, 1e](project.md#sources)).
- In the [coding manual](annotation.md#coding-manual), define categories and show how to handle
  ambiguous cases ([Törnberg, 2024, §4](llms.md#sources)).
- When annotators revise the rules, check whether earlier labels need revision
  ([Klie et al., 2024, §3.4](annotation.md#sources)).

## Sources

- [Wilson et al. (2017)](project.md#sources) on preserving the original data.
- [Törnberg (2024)](llms.md#sources) on defining categories for text annotation.
- [Klie et al. (2024)](annotation.md#sources) on revising annotations.
- Berez-Kroeker, A. L., Gawne, L., Kung, S. S., Kelly, B. F., Heston, T., Holton, G., Pulsifer, P., Beaver, D. I.,
  Chelliah, S., Dubinsky, S., Meier, R. P., Thieberger, N., Rice, K., & Woodbury, A. C. (2018). Reproducible
  research in linguistics: A position statement on data citation and attribution in our field. Linguistics,
  56(1), 1–18. <https://doi.org/10.1515/ling-2017-0032>

## Glossing conventions

- Comrie, B., Haspelmath, M., & Bickel, B. (2015). The Leipzig Glossing Rules. Conventions for interlinear
  morpheme-by-morpheme glosses (last change 31 May 2015). Max Planck Institute for Evolutionary Anthropology.
  <https://www.eva.mpg.de/lingua/pdf/Glossing-Rules.pdf>
