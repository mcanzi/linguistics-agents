# Spreadsheets

Spreadsheets suit data entry and storage (Broman & Woo, 2018, §1).
Keep calculations and plots in a separate file to protect the [raw data](data.md#raw-and-derived-data)
(Broman & Woo, 2018, §9).

## Planning the sheet

- Use a [rectangular table](tidy_tables.md) with one header row and one column per variable
  (Broman & Woo, 2018, §7). Give each type of observational unit its own table
  ([Wickham, 2014, §2.3](tidy_tables.md#sources)).
- Use short, descriptive names without spaces (Broman & Woo, 2018, §3). Keep the same names
  and identifiers across files (Broman & Woo, 2018, §2).
- Limit entries to allowed labels or a numeric range with data validation (Broman & Woo, 2018, §12).
- Write dates as YYYY-MM-DD (Broman & Woo, 2018, §4).

## Entering data

- Repeat a value that applies to several rows so that sorting preserves the information
  (Broman & Woo, 2018, §5).
- Use one nonnumeric code for [missing values](missing_data.md), such as `NA`, and give the
  reason in another column (Broman & Woo, 2018, §2). Keep a count of zero distinct from a
  missing count (Wickham, 2014, Table 9).
- Put a single value in each cell and the units in the [data dictionary](data_dictionary.md)
  (Broman & Woo, 2018, §6). Avoid merged cells (Broman & Woo, 2018, §6).
- Flag doubtful values in a column because colour can disappear on export (Broman & Woo, 2018, §10).

## Automatic changes

Excel can interpret identifiers such as `Oct-4` as dates (Broman & Woo, 2018, §4).
For entries that must remain literal, set the column format to text before entry
(Broman & Woo, 2018, §12). Changing an existing date column to text can expose the numbers
Excel uses to store dates (Broman & Woo, 2018, §4).

## Files

Save a copy as plain text with commas or tabs between fields (Broman & Woo, 2018, §13).
Write-protect the finished file and keep backups in more than one place (Broman & Woo, 2018, §11).
Use code to rearrange existing files so the steps can be repeated (Broman & Woo, 2018, Summary).

## Checks after import

- Check dates after reading the file (Broman & Woo, 2018, §4).
- Check that labels use consistent spelling, case and spacing (Broman & Woo, 2018, §2).
  For example, `yes`, `Yes` and `yes ` are three distinct strings.
- Examine distributions and missing values as part of [screening](cleaning.md)
  ([Huebner et al., 2020, Data screening](cleaning.md#sources)).

## Sources

- Broman, K. W., & Woo, K. H. (2018). Data organization in spreadsheets. The American Statistician, 72(1), 2–10.
  [doi:10.1080/00031305.2017.1375989](https://doi.org/10.1080/00031305.2017.1375989).
- [Huebner et al. (2020)](cleaning.md#sources) on screening.
- [Wickham (2014)](tidy_tables.md#sources) on observational units and missing counts.
