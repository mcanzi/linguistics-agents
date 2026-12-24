# Data dictionary

A dictionary records what each column of a [derived table](data.md#raw-and-derived-data) means. Give the exact name,
meaning and units of each variable ([Broman & Woo, 2018, §8](spreadsheets.md#sources)).
Putting the dictionary in a table lets programs read it (Broman & Woo, 2018, §8).
Column names follow the [project layout](project.md#names), and rows and
columns the [tidy layout](tidy_tables.md).

## data-dict.yaml

`data/data-dict.yaml` describes every derived table, column by column, in the data-dict format of the tidyverse team.
It is a YAML file. For CSV and TSV use the block layout below with `name` first. Compare headers with the column names
in the dictionary. The format is an early preview (version 0.0.3 of the tool, 0.1.0 of the format) and may change
before its version 1.0.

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

Use descriptive variable names ([Wilson et al., 2017, 1c](project.md#sources)).
The agent asks the researcher about unexplained columns, measurements and missing values.
In this example each table takes the name of its file without the extension.
The [specification](#standards-and-documentation) defines `origin` as a link to the code
that produced the data. A relative path starts at the dictionary's folder.
Use `display: restricted` and invented examples for personal data. This setting asks software to
omit a column from ordinary displays. It cannot enforce access restrictions.

The `range` field gives the observed minimum and maximum. To enforce a limit use an `assert`
expression (data-dict specification, “Representative values”).

For the example above, put both Parquet files beside the dictionary. Paths under `source` are relative to the
dictionary. For CSV and TSV, omit the Parquet entries. In this example the researcher checks the dictionary and the
data locally with the data-dict tool.

```sh
data-dict validate-spec data/data-dict.yaml
data-dict validate-data data/data-dict.yaml
data-dict render data/data-dict.yaml -o output/data-dict.html
```

Run `validate-data` separately to check Parquet values. To start a new dictionary, run
`data-dict draft data/formants.parquet data/speakers.parquet -o data/draft.yaml` and review the draft before copying
entries. R users can use the `datadict` package.

### Installing data-dict

The researcher installs the tool with `uv tool install data-dict-yaml`.

### With project tools

`check_project.R` runs `validate-spec` when available. It checks derived table names and compares CSV and TSV headers
with the dictionary. Other recognised formats require [review](personal_data.md).

## Sources

- [Broman & Woo (2018)](spreadsheets.md#sources) on dictionaries, units and names.
- [Wilson et al. (2017)](project.md#sources) on descriptive names.

## Standards and documentation

- data-dict: the data-dict.yaml specification, version 0.1.0 (`data-dict spec`). <https://data-dict.tidyverse.org/>
