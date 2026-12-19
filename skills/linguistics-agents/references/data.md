# Data

## Raw and derived data

Raw data include recordings, experiment output, annotation files, corpus exports and questionnaires. They go into
`data/raw/`, which is read-only and kept out of Git, and they are never changed. When a raw file is wrong, tell the
researcher. Correct it in code and record the reason in `decisions.md`.

Analysis code produces derived data such as cleaned tables, measurements and counts. They go into `data/`,
are committed when they hold no personal data, and are described in `data/data-dict.yaml`. Each derived table has
one row per observation and one column per variable, with the column names of [project.md](project.md).

### With project tools

Ask the researcher before moving an export. On systems with `mv -n`, run `mv -n export.csv data/raw/` for each
file the researcher names. The hook checks that the name is unused.
The `-n` option prevents overwriting a file even if it appears after the check. If the name is taken,
leave both files in place and tell the researcher.

## Formats

| Data | Format |
|---|---|
| Tables | UTF-8 CSV or Parquet for large tables |
| Spreadsheets received from others | kept as they are in `data/raw/`, and read into code from there |
| Recordings | WAV or FLAC ([phonetics.md](phonetics.md)) |
| Annotations | the tool's own text format, such as Praat TextGrid, ELAN EAF ([fieldwork.md](fieldwork.md)) |
| Treebanks | CoNLL-U with one token per line in ten tab-separated columns, sentences separated by blank lines, comments starting with `#` |
| Child language and conversation corpora | CHAT, the format of TalkBank and CHILDES |
| Annotated texts | TEI XML |

Open text formats can be read by any software, now and later. Write derived tables as CSV unless they are too large
to handle, and then as Parquet. In R use `nanoparquet::write_parquet()`, which needs no other packages but
supports only flat tables. In Python use pandas or polars.

## Corpora

Check the licence of every corpus before using it, and tell the researcher what it allows. Many corpora may not be
redistributed. They stay in `data/raw/`, and the project commits only what the licence allows, such as counts or
short examples. The README names each corpus with its version, where it came from and when, and its licence.

## Checking data steps

After each import, join, filter or reshape, check and report the following.

- Count rows, participants, speakers and items before and after the operation.
- Check for lost and duplicate keys after a join. For a join that should preserve row count, also check
  `stopifnot(nrow(joined) == nrow(tokens))`.
- List factor levels and the range of each measure.
- Count missing values in each column and explain why they are missing.

Generate a table of exclusions from the analysis code.
Count distinct participants and items before and after each step. An item is removed only when its last
observation disappears. Include zero counts and keep the rule order.

### With project tools

Use `assets/exclusions.csv` for the columns and register the table as a result in `study.json`.

## data-dict.yaml

`data/data-dict.yaml` describes every derived table, column by column, in the data-dict format of the tidyverse team. It
is a YAML file. For CSV and TSV use the block layout below with `name` first. Compare headers with
the column names in the dictionary. The format is an early preview (version 0.0.3 of the tool,
0.1.0 of the format) and may change before its version 1.0.

```yaml
$version: 0.1.0
$learn_more: https://data-dict.tidyverse.org/
name: vowel_study
label: Vowel study
description: Formant measurements of stressed and unstressed vowels, and the speakers who produced them.
origin: ../analysis/01_preprocessing.qmd
tables:
  - name: formants
    label: Formant measurements
    source:
      parquet: formants.parquet
    description: One row per vowel token, measured at the vowel midpoint.
    columns:
      - name: speaker
        label: Speaker code
        description: The project's code for the speaker, as in the speakers table.
        type: string
        constraints: [required]
        examples: [S01, S02, S03]
      - name: vowel
        type: enum
        values: {i: close front, a: open, u: close back}
      - name: f1_hz
        label: First formant at the vowel midpoint
        type: number(quantity)
        units: Hz
        range: [150, 1200]
      - name: stressed
        type: boolean
  - name: speakers
    label: Speakers
    source:
      parquet: speakers.parquet
    description: One row per speaker.
    columns:
      - name: speaker
        label: Speaker code
        type: string
        constraints: [primary_key]
        examples: [S01, S02, S03]
      - name: age_group
        type: enum
        values: {younger: 18 to 30 years, older: 60 years and over}
```

Write descriptions with the researcher. Ask what each column means, how it was measured and why values are missing,
and never guess. A table's name is the stem of its file (`formants` for `data/formants.csv`), and `origin` points to
the code that made the data, relative to the dictionary. If a column must contain personal data, use
`display: restricted` and invented examples.

For the example above, put both Parquet files beside the dictionary. Paths under `source` are relative
to the dictionary. For CSV and TSV, omit the Parquet entries.
In this example the researcher checks the dictionary and the data locally with the data-dict tool.

```sh
data-dict validate-spec data/data-dict.yaml
data-dict validate-data data/data-dict.yaml
data-dict render data/data-dict.yaml -o output/data-dict.html
```

Run `validate-data` separately to check Parquet values. To start a new dictionary, run `data-dict draft data/formants.parquet data/speakers.parquet -o data/draft.yaml`
and review the draft before copying entries. R users can use the `datadict` package.

### Installing data-dict

The researcher installs the tool with `uv tool install data-dict-yaml`.

### With project tools

`check_project.py` runs `validate-spec` when available. It checks derived table names and compares
CSV and TSV headers with the dictionary. Other recognised formats require [review](privacy.md).

## Comparing versions of a table

When code changes, compare the derived data before and after. For CSV files, Git shows the changed lines
(`git diff data/formants.csv`, or `git diff --stat data/` for a summary). For Parquet files, data-diff compares two
files by rows, columns and cells, matched on key columns. It has no released binaries yet and is built from its
[source](https://github.com/hadley/data-diff).

## Checksums of raw data

Record the SHA256 checksum of each input in the [reproduction plan](replication.md). Check that file names
contain no identifying information before committing the plan.

## Sharing and citing data

Reproducible research gives others the original data, so that they can check the analysis. A replication collects
new data (Berez-Kroeker et al. 2018). Bochynska et al. (2023) found a statement or link about raw data
in 5 of 139 articles with primary data (3.6%) published in 2018 and 2019. They checked access separately
and counted data available only on request as inaccessible. Of the 188 empirical articles from those years,
3 shared an analysis script.

Put the derived data and the code in a general repository such as Zenodo, OSF or Dataverse,
or one for linguistics such as TROLLing, IRIS or CLARIN. Data that cannot be shared, such as recordings without consent for sharing, are declared in the paper with
the reason, and their metadata are shared. Derived data are often easier to anonymise than raw data, for example
with ages in bands.

Data that support claims are cited like publications, in a repository that gives a persistent identifier, with access
conditions that respect consent and licensing. Restricted data are cited too, by those allowed to use them. A citation
names the version used. The minimal reference is

> Author, Date, Title, Publisher, Locator.

The full reference adds roles, the version and the date accessed.

> Author, Other attribution (roles), Date, Title, Publisher, Locator, Version, Date accessed.

In the text, a citation can point to a file and a stretch of time in the data, as in this example from the Tromsø
recommendations (Kendall & Farrington 2018: DCA_se1_ag1_m_04_1, 00:00:21.1564–00:00:32.5222). The date accessed is
needed when the data change over time without versions.

## Sources

- Berez-Kroeker, A. L., Gawne, L., Kung, S. S., Kelly, B. F., Heston, T., Holton, G., Pulsifer, P., Beaver, D. I.,
  Chelliah, S., Dubinsky, S., Meier, R. P., Thieberger, N., Rice, K., & Woodbury, A. C. (2018). Reproducible
  research in linguistics: A position statement on data citation and attribution in our field. Linguistics,
  56(1), 1–18. <https://doi.org/10.1515/ling-2017-0032>
- Bochynska, A., Keeble, L., Halfacre, C., Casillas, J. V., Champagne, I.-A., Chen, K., Röthlisberger, M.,
  Buchanan, E. M., & Roettger, T. B. (2023). Reproducible research practices and transparency across linguistics.
  Glossa Psycholinguistics, 2(1), 18. <https://doi.org/10.5070/G6011239>
- Wilson, G., Bryan, J., Cranston, K., Kitzes, J., Nederbragt, L., & Teal, T. K. (2017). Good enough practices in
  scientific computing. PLOS Computational Biology, 13(6), e1005510. <https://doi.org/10.1371/journal.pcbi.1005510>

## Standards and documentation

- Berez-Kroeker, A. L., Andreassen, H. N., Gawne, L., Holton, G., Kung, S. S., Pulsifer, P., Collister, L. B., The Data
  Citation and Attribution in Linguistics Group, & the Linguistics Data Interest Group (2018). *The Austin Principles of
  Data Citation in Linguistics* (Version 1.0). <https://site.uit.no/linguisticsdatacitation/austinprinciples/>
- Andreassen, H. N., Berez-Kroeker, A. L., Collister, L., Conzett, P., Cox, C., De Smedt, K., McDonnell, B., &
  Research Data Alliance Linguistic Data Interest Group (2019). *Tromsø recommendations for citation of research
  data in linguistics*. <https://doi.org/10.15497/rda00040>
- data-dict: the data-dict.yaml specification, version 0.1.0 (`data-dict spec`). <https://data-dict.tidyverse.org/>
- Csárdi, G., & Mühleisen, H. nanoparquet. <https://nanoparquet.r-lib.org/>
