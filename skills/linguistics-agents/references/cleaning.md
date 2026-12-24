# Cleaning data

Cleaning aims to find and correct errors (Huebner et al., 2020, Background). Screening describes data properties
that may affect the analysis (Huebner et al., 2020, Background). Keep the [raw files](data.md#raw-and-derived-data)
as collected ([Wilson et al., 2017, 1a](project.md#sources)).

## Screening, diagnosing and editing

1. List the expected range and allowed values for each variable in the [data dictionary](data_dictionary.md)
   ([Broman & Woo, 2018, §8](spreadsheets.md#sources)).
2. Examine distributions and [missing values](missing_data.md) before testing the research hypothesis
   (Huebner et al., 2020, Data screening). Check whether the participants’ characteristics match
   expectations and how departures might affect the conclusions (Huebner et al., 2020, Table 5, point 4).
3. In a [spreadsheet](spreadsheets.md), flag doubtful values in a separate column
   (Broman & Woo, 2018, §10). For example, the authors show a possible outlier first marked by
   colour and then recorded as a variable (Broman & Woo, 2018, Figure 10).
4. Write code for the changes you make and document any manual steps (Wilson et al., 2017, 1e).
   For changes to a [registered exclusion rule](preregistration.md), record when and why you changed it
   ([Willroth & Atherton, 2024, Table 1](preregistration.md#sources)).

## Worked example

Suppose a rating scale runs from 1 to 7. A value of 9 is outside that range. Two possible
explanations are a typing error and a code for a missing answer. A range check alone cannot
distinguish them. If 9 was a missing value code, recode it as missing for analysis
(Wilson et al., 2017, 1c). Keep the reason in another column (Broman & Woo, 2018, §2).

## Reporting

Only ten of the 25 observational studies reviewed by Huebner et al. (2020, Data cleaning)
mentioned cleaning, and one supplied the code.

- Give the share of records that needed correction or say that no substantial cleaning was needed
  (Huebner et al., 2020, Discussion).
- Describe the planned rules in Methods and explain any changes prompted by screening
  (Huebner et al., 2020, Table 5, point 3).
- Report the findings that affect the analysis in the paper and give the full results in a supplement
  (Huebner et al., 2020, Table 5, point 1). Discuss their consequences for interpretation
  (Huebner et al., 2020, Table 5, point 2).

## Sources

- [Broman & Woo (2018)](spreadsheets.md#sources) on allowed values and flags.
- Huebner, M., Vach, W., le Cessie, S., Schmidt, C. O., & Lusa, L., on behalf of the Topic Group
  “Initial Data Analysis” of the STRATOS initiative (2020). Hidden analyses: A review of reporting
  practice and recommendations for more transparent reporting of initial data analyses.
  BMC Medical Research Methodology, 20, 61.
  [doi:10.1186/s12874-020-00942-y](https://doi.org/10.1186/s12874-020-00942-y).
- [Willroth & Atherton (2024)](preregistration.md#sources) on changes to registered plans.
- [Wilson et al. (2017)](project.md#sources) on preserving originals and recording changes.
