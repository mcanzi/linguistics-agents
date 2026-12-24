# Table structure

In a tidy dataset each variable has a column, each observation has a row and each type of
observational unit has a table (Wickham, 2014, §2.3). Preserve the layout of the
[raw files](data.md#raw-and-derived-data) ([Wilson et al., 2017, 1a](project.md#sources)).
For manual entry see [spreadsheets](spreadsheets.md).

## Finding the observation

The design determines which combinations of values should occur (Wickham, 2014, §2.2).
For example, suppose each participant responds to each item once.

| Table | One row per | Key |
|---|---|---|
| Measurements | Response | `participant`, `item` |
| Participants | Person | `participant` |
| Items | Stimulus | `item` |

Repeating facts about a participant on every trial can introduce inconsistencies
(Wickham, 2014, §3.4). Store them once and join the tables for analysis (Wickham, 2014, §3.4).
For repeated sessions, compare Wickham’s (2014, §4.3, Table 14) two layouts.
Left and right arm lengths can be two variables, while lengths measured on two days can be
two observations (Wickham, 2014, §4.3).

## Common problems

| Constructed example | Change | Method |
|---|---|---|
| `score_2023`, `score_2024` | Gather into `year` and `score` | Wickham (2014, §3.1) |
| `young_casual` | Separate into `age_group` and `register` | Wickham (2014, §3.2) |
| A column names the measure, F1 or F2 | Give each measure a column if both describe the same token | Wickham (2014, §3.3) |
| Age repeated on every trial | Move it to the participant table if measured once | Wickham (2014, §3.4) |
| One file per participant | Add a column for the file name and combine the tables | Wickham (2014, §3.5) |

## Worked example

Suppose each person was due to give one score per year and the 2023 score for `p3` is missing.

```r
wide <- data.frame(
  participant = c("p1", "p2", "p3"),
  score_2023 = c(12, 15, NA),
  score_2024 = c(14, 18, 11)
)
long <- tidyr::pivot_longer(
  wide,
  cols = c(score_2023, score_2024),
  names_to = "year",
  names_prefix = "score_",
  names_transform = as.integer,
  values_to = "score"
)
stopifnot(
  nrow(long) == 2 * nrow(wide),
  !anyDuplicated(long[c("participant", "year")])
)
```

### Checks and reporting

Three participants and two years give six rows. The code checks that no participant and year
combination occurs twice. Keep the row for the planned but [missing measurement](missing_data.md)
(Wickham, 2014, §2.2). Combinations that cannot occur, such as a measurement on 31 April,
can be omitted (Wickham, 2014, §§2.2 and 3.3).

## Combining files

Use consistent variable names, category labels and missing value codes across files
([Broman & Woo, 2018, §2](spreadsheets.md#sources)).
If layouts change across years, reshape each compatible set before combining them (Wickham, 2014, §3.5).
Record the original file name in a column (Wickham, 2014, §3.5).
See [checking data steps](data.md#checking-data-steps).

## Other layouts

Arrays can make matrix operations efficient (Wickham, 2014, §§3.1 and 6).
Even when model input is a tidy table, fitting a regression can involve expanding a categorical variable
into several design matrix columns (Wickham, 2014, §4.3).

## Sources

- Wickham, H. (2014). Tidy data. Journal of Statistical Software, 59(10), 1–23.
  [doi:10.18637/jss.v059.i10](https://doi.org/10.18637/jss.v059.i10).
- [Broman & Woo (2018)](spreadsheets.md#sources) on rectangular tables and separate files for each unit.
- [Wilson et al. (2017)](project.md#sources) on preserving raw data.
