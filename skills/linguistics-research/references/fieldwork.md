# Fieldwork, documentation and typology

## Speakers and communities

Speakers and their communities decide what happens with fieldwork data. Consent covers who may hear, see and reuse
each recording, now and later, and it can differ from speaker to speaker. Some speakers want to be named and credited.
Others must stay anonymous. Record these wishes in the metadata, and follow them in everything the project shares.
Data about Indigenous peoples follow the CARE principles of collective benefit, authority to control, responsibility
and ethics alongside the FAIR principles for data sharing.

Recordings and transcripts are personal data ([privacy.md](privacy.md)). Some archives, such as PARADISEC, forbid
uploading their data to online services that keep them, and that includes AI models in the cloud.

## ELAN

ELAN annotates audio and video. Its `.eaf` files are XML in Unicode, with annotations on tiers that can depend on
each other. A transcription tier can have dependent tiers for words, morphemes, glosses and translations. Annotations
are aligned to the media or refer to other annotations. Controlled vocabularies keep the values of a tier
consistent. Keep each `.eaf` file under the name of its media file.

Read `.eaf` files with `pympi-ling` in Python or `phonfieldwork` in R, or parse the XML. A
derived table then has one row per annotation, with the file, the tier, the start and end times in milliseconds,
and the value.

## FLEx

Export lexicons and interlinear texts from FLEx to XML for analysis and archiving. Keep the exports in `data/raw/`,
dated, since the FLEx project itself keeps changing.

## Glosses

Glossed examples follow the Leipzig Glossing Rules ([writing.md](writing.md)). In tables, keep the example, the
segmented form, the gloss and the translation in separate columns, with one row per example, so that code can
check that the number of morphemes and glosses agree.

## Language identifiers

Every language and variety in the metadata has a Glottocode, and an ISO 639-3 code when it has one.

- A Glottocode has four letters or digits followed by four digits (`stan1295` for German). Glottolog never retires
  them, and it has codes for dialects and families too. Cite the Glottolog version used (5.4 in December 2026).
- ISO 639-3 codes have three letters and are assigned by SIL Global. Codes are retired when they turn out not to
  name a distinct language, so record the date with the code.

## Archives

Deposit recordings, annotations and metadata in a language archive, which keeps them with access conditions set by
the depositor. Examples are PARADISEC, ELAR, AILLA and The Language Archive. PARADISEC requests the following formats.

- Record WAV audio as close to 24 bit and 96 kHz as possible. Prefer a few long files to many small ones.
- Provide MKV video for the archival master and MP4 for access.
- Use plain text, PDF, XML or OpenDocument for text, TIFF for images and PDF/A for field notes.
- Keep ELAN files unchanged and give them the same base name as their media file.
- Include metadata with ISO 639-3 codes, dates as YYYY-MM-DD, and the role of each person (speaker, consultant,
  recorder, transcriber, translator).

Only registered users can access primary records, and the depositor decides who may download files that are not
open. Cite archived data with the archive's identifier ([data.md](data.md)). Examples in a grammar or a paper cite
the archived recording or text they come from, down to the time code, so that readers can check them in context, as
far as the speakers' privacy allows (Berez-Kroeker et al. 2018).

## Typological data

CLDF (Cross-Linguistic Data Formats) stores comparative data as CSV files in UTF-8 with a JSON metadata file, based
on the W3C standards for tabular data on the web. It covers wordlists with cognate judgements, structure datasets
such as feature databases, and dictionaries. Languages are referenced by Glottocode, so their names are not repeated in
every table. The Python package `pycldf` reads, writes and validates CLDF datasets.

- Cite every database with the version used, such as the Zenodo DOI of a CLDF release.
- Account for geography and genealogy when sampling languages. Use Glottolog's classification for families.
- Coding decisions (how a feature was decided for each language, from which source) go into `decisions.md` or a
  source column, with page numbers.

## Sources

- Berez-Kroeker, A. L., Gawne, L., Kung, S. S., Kelly, B. F., Heston, T., Holton, G., Pulsifer, P., Beaver, D. I.,
  Chelliah, S., Dubinsky, S., Meier, R. P., Thieberger, N., Rice, K., & Woodbury, A. C. (2018). Reproducible
  research in linguistics: A position statement on data citation and attribution in our field. *Linguistics*,
  56(1), 1–18. <https://doi.org/10.1515/ling-2017-0032>
- Carroll, S. R., Garba, I., Figueroa-Rodríguez, O. L., Holbrook, J., Lovett, R., Materechera, S., Parsons, M.,
  Raseroka, K., Rodriguez-Lonebear, D., Rowe, R., Sara, R., Walker, J. D., Anderson, J., & Hudson, M. (2020). The
  CARE principles for Indigenous data governance. *Data Science Journal*, 19, 43. <https://doi.org/10.5334/dsj-2020-043>
- The Language Archive. ELAN. <https://archive.mpi.nl/tla/elan>
- Hammarström, H., Forkel, R., Haspelmath, M., & Bank, S. (Eds.). *Glottolog 5.4*. <https://glottolog.org>
- SIL Global. ISO 639-3. <https://iso639-3.sil.org/about>
- PARADISEC. Deposit, file formats, metadata and access conditions. <https://www.paradisec.org.au/deposit/>
- Cross-Linguistic Data Formats. <https://cldf.clld.org/>
