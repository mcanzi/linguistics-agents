# Feature tables across languages

Use one row per observation and link each value to a language, a feature and at least one source
(Forkel et al., 2018, Figure 1 and Data model). For printed descriptions, the reference can include
a page number (Forkel et al., 2018, Data model). The value describes the language as documented in
the source (Forkel et al., 2018, Data model).

Suppose there is one description for each of six languages. Three report a feature, one reports
its absence and two never discuss it. The share among languages with a known value is 3 / 4 = 75%.
The coverage is 4 / 6.

- Choose reference catalogues appropriate to the data, such as Glottolog or ISO 639-3 for language
  identifiers and Concepticon for lexical concepts (Forkel et al., 2018, Reference catalogues).
- [Cite the data](data_citation.md) and specify the passages used
  ([Berez-Kroeker et al., 2018, §2](glossing.md#sources)).
- Languages within a family can share features through inheritance
  ([Winter & Grice, 2021, §3.3](related_observations.md#sources)).
  Neighbouring languages can also share features through contact
  (Winter & Grice, 2021, §3.2). For modelling these dependencies see
  [related languages](related_languages.md).

## Coverage by family

Suppose the four languages with known values all belong to one family and the two undocumented
values belong to a second family. The data cover four of six languages but only one of two families.

## Cross-Linguistic Data Formats

CLDF links tables through JSON metadata (Forkel et al., 2018, Figure 2).
The Wordlist module covers lexical data and StructureDataset covers grammatical features
(Forkel et al., 2018, Basic modules in CLDF). The Python package `pycldf` reads, writes and
validates datasets (Forkel et al., 2018, A Python API).

## Sources

- [Berez-Kroeker et al. (2018)](glossing.md#sources) on locating the evidence.
- Forkel, R., List, J.-M., Greenhill, S. J., Rzymski, C., Bank, S., Cysouw, M., Hammarström, H., Haspelmath, M.,
  Kaiping, G. A., & Gray, R. D. (2018). Cross-Linguistic Data Formats, advancing data sharing and re-use in comparative
  linguistics. Scientific Data, 5, 180205. [doi:10.1038/sdata.2018.205](https://doi.org/10.1038/sdata.2018.205).
- [Winter & Grice (2021)](related_observations.md#sources) on dependence between languages.

## Standards and documentation

- Cross-Linguistic Data Formats. <https://cldf.clld.org/>
- Hammarström, H., Forkel, R., Haspelmath, M., & Bank, S. (Eds.). Glottolog 5.4. <https://glottolog.org>
- SIL Global. ISO 639-3. <https://iso639-3.sil.org/about>
