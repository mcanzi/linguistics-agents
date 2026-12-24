# Data

Give each table a [tidy layout](tidy_tables.md) (Hart et al., 2016, rule 5). Describe the variables
in a [data dictionary](data_dictionary.md) ([Broman & Woo, 2018, §8](spreadsheets.md#sources)).
See also [cleaning](cleaning.md), [participants](participants.md),
[feature tables across languages](crosslinguistic_data.md) and [sharing and citing data](data_citation.md).

## Raw and derived data

Raw data include recordings, experiment output, annotation files, corpus exports and questionnaires. Keep them
as collected because later analyses and checks start from them (Wilson et al., 2017, 1a).
They go into `data/raw/`, which is read-only and kept out of Git. Tell the researcher about
errors in raw files. Script corrections (Wilson et al., 2017, 1e). In this skill `decisions.md` records the reason.
A checksum can reveal whether a raw file changed during storage or transfer (Hart et al., 2016, rule 3).
This skill records checksums in the [study plan](study_plan.md).

Hart et al. (2016, rule 9) recommend two copies on site and one elsewhere with the same protection.
Test the backups regularly (Hart et al., 2016, rule 9). If raw data cannot be copied, for example from a database that
changes, record the query and details such as the version or retrieval date (Wilson et al., 2017, 1a).

Analysis code produces derived data such as cleaned tables, measurements and counts. This skill describes
derived tables in `data/data-dict.yaml` and stores them in `data/` subject to [privacy restrictions](privacy.md).
See [column names](project.md#names).
Document any manual steps (Wilson et al., 2017, 1e).

### With project tools

Ask the researcher before moving an export. On systems with `mv -n`, run `mv -n export.csv data/raw/` for each file
the researcher names. The hook checks that the name is unused. The `-n` option tells `mv` to skip existing files.
If the name is taken, leave both files in place and tell the researcher.

## Formats

Examples of file formats and this skill’s defaults follow.

| Data | Format |
|---|---|
| Tables | UTF-8 CSV or Parquet for large tables |
| [Spreadsheets](spreadsheets.md) received from others | kept as they are in `data/raw/`, and read into code from there |
| [Recordings](phonetics.md#recordings) | WAV or FLAC |
| Annotations | the tool's own text format, such as Praat TextGrid, ELAN EAF ([file formats](transcripts.md#file-formats)) |
| Treebanks | CoNLL-U has ten tab-separated fields per word line. Multiword tokens and empty nodes can have additional lines. |
| Child language and conversation corpora | CHAT, the [format](transcripts.md#file-formats) of TalkBank and CHILDES |
| Wordlists and feature tables across languages | [CLDF](crosslinguistic_data.md) ([Forkel et al., 2018, Data model](crosslinguistic_data.md#sources)) |
| Annotated texts | TEI XML |

Archive data in formats with public specifications, such as CSV for tables (Hart et al., 2016, rule 4).
In R, `nanoparquet::write_parquet()` writes flat tables.

## Corpora

This skill asks the researcher to check what the corpus licence permits before sharing any files.
Record [how the query produced the counts](corpora.md#from-query-to-counts), including the version or date
(Wilson et al., 2017, 1a). In this layout corpus exports stay in `data/raw/`.

## Checking data steps

A join matches rows on shared variables ([Wickham, 2014, §4.1](tidy_tables.md#sources)).
For example, suppose two tokens from speaker A and one from B each need a speaker label.
If an inner join finds two rows for A and none for B, it returns four rows.
With one token each from A and B it returns two rows, both for A.
In the second case, `nrow(joined) == nrow(tokens)` is true even though B is gone.

Use a [test with a known answer](code.md#checking-results) for data processing code
(Wilson et al., 2017, 2i). Examine distributions and missing values before fitting the model
([Huebner et al., 2020, Data screening](cleaning.md#sources)). Report
[exclusions](experiments.md#participants-and-exclusions) and [missing values](missing_data.md#reporting).

### With project tools

Use `assets/exclusions.csv` for the columns and register the table as a result in `study.json`.

## Comparing versions of a table

Compare intermediate results to locate discrepancies ([Sandve et al., 2013, rule 5](reproducibility.md#sources)).
For a tracked CSV, `git diff -- data/formants.csv` shows unstaged changes.
For a summary across the folder use `git diff --stat -- data/`.

## Sources

- Hart, E. M., Barmby, P., LeBauer, D., Michonneau, F., Mount, S., Mulrooney, P., Poisot, T., Woo, K. H.,
  Zimmerman, N. B., & Hollister, J. W. (2016). Ten simple rules for digital data storage. PLOS Computational Biology,
  12(10), e1005097. [doi:10.1371/journal.pcbi.1005097](https://doi.org/10.1371/journal.pcbi.1005097).
- [Broman & Woo (2018)](spreadsheets.md#sources) on data dictionaries.
- [Forkel et al. (2018)](crosslinguistic_data.md#sources) on CLDF.
- [Huebner et al. (2020)](cleaning.md#sources) on missing data.
- [Wickham (2014)](tidy_tables.md#sources) on joins.
- [Sandve et al. (2013)](reproducibility.md#sources) on intermediate results.
- [Wilson et al. (2017)](project.md#sources) on raw data, scripts and backups.

## Standards and documentation

- Universal Dependencies. CoNLL-U format. <https://universaldependencies.org/format.html>
- Git. git-diff. <https://git-scm.com/docs/git-diff>
- Csárdi, G., & Mühleisen, H. nanoparquet. <https://nanoparquet.r-lib.org/>
