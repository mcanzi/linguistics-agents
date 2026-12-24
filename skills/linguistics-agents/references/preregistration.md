# Preregistration

A preregistration records plans before data collection or analysis. Readers can distinguish planned analyses
from later choices if the report identifies departures from the plan (Willroth & Atherton, 2024, introduction).

## Registering a study

Specify the questions, hypotheses, methods and criteria for interpreting the results (Willroth & Atherton,
2024, introduction). Where the analysis depends on a check, state what to do for each outcome of that check
(Willroth & Atherton, 2024, “Preventing deviations and unregistered steps”). Drafting the analysis code
can reveal choices that the plan leaves open (Willroth & Atherton, 2024, “Preventing deviations and unregistered steps”).

For a new analysis of existing data, van den Akker et al. (2021) provide a template.

- Identify the dataset and subset (Q5). Give access instructions and dates for each author, and identify
  whose copy the analysis will use (Q7–8).
- Record each author’s previous work on the data and relevant prior knowledge (Q17–18). If the authors
  already know the association they want to test, the authors of the tutorial advise using other data for
  a confirmatory test (Q18).
- Define the variables and how to combine items (Q12). Estimate the sample available after exclusions,
  [missing data](missing_data.md) and outlier handling (Q13–15). Use that sample for [power](power.md)
  or precision calculations (Q21).
- Specify the model for each hypothesis (Q19), the decision criteria and any adjustment for multiple tests
  (Q22). Plan what to do if a model [fails to converge](convergence.md) (Q23) and which
  [sensitivity analyses](analysis_choices.md), if any, to run (Q24).

## Linking a prediction to a decision

In the secondary analysis example, one hypothesis has three outcomes (van den Akker et al., 2021, Q19).
The authors define what results across those outcomes would count as full, partial or no support
(van den Akker et al., 2021, Q22).

## Worked example

In this constructed example, H1 names gaze duration on the target as the only [reading measure](reading_measures.md).
The analyst inspects four measures and finds a difference only in total viewing time.

- Substituting total viewing time for gaze duration changes the registered outcome
  (Willroth & Atherton, 2024, Table 2).
- Adding a test of total viewing time leaves the original test intact. Identify that extra test as unregistered
  when first reporting it (Willroth & Atherton, 2024, “What is considered a deviation?”).
- If the plan only said “reading time”, the choice of measure fills a gap in the plan. Report it separately
  from changes to explicit decisions (Willroth & Atherton, 2024, “Unregistered steps”).

## Following the registration

Record departures as they occur and review the registration again when writing the paper (Willroth & Atherton,
2024, text following Table 1). For each change, give the original wording, what changed, why, when and how
it affects interpretation (Willroth & Atherton, 2024, Table 1). Say whether the results were already known
(Willroth & Atherton, 2024, “Timing of deviation”).

This skill uses the following records. Ask for the dated registration and identify the applicable version.

1. Add one row per hypothesis to `preregistration.csv`, with the direction, outcome, unit, contrast, analysis file and
   result ID. Link the registration and use stable IDs throughout.
2. Before fitting, compare the code with the registered plan and report discrepancies to the researcher. Keep the
   original specification.
3. Log each agreed departure in `decisions.md` with the reason, the alternatives, what was already known and how many
   participants had finished.
4. Refer to that decision in the `deviation` field. For an unchanged analysis write “none” and leave `decision_date`
   empty. For a hypothesis that could not be tested, leave `result_id` empty and give the reason in `deviation`.
5. For each departure or untested hypothesis, put the decision date and hypothesis ID together on one line of
   `decisions.md`. Write dates as `YYYY-MM-DD`.

## Checking coverage

Report untested hypotheses as departures (Willroth & Atherton, 2024, Table 2). Where possible, present the
registered and revised results together so readers can judge whether the conclusion changed
(Willroth & Atherton, 2024, text following Table 1).

For this skill, compare the manuscript with the registration’s list of IDs, including tests with null findings.
Trace each ID to its result or dated explanation.
The researcher checks restricted records locally and keeps them out of the archive.

### With project tools

Use the [template](../assets/preregistration.csv). With permission to share it, include `preregistration.csv` in
`files` in `study.json`. Copy the original IDs into `"hypotheses": ["H1", "H2"]`. Run
`Rscript --vanilla tools/run.R workflow check` to check IDs, row completeness, result links and dated decisions.

## Sources

- Willroth, E. C., & Atherton, O. E. (2024). Best laid plans: A guide to reporting preregistration deviations.
  Advances in Methods and Practices in Psychological Science, 7(1).
  [doi:10.1177/25152459231213802](https://doi.org/10.1177/25152459231213802).
- Van den Akker, O. R., Weston, S., Campbell, L., Chopik, B., Damian, R., Davis-Kean, P., Hall, A., Kosie, J., Kruse,
  E., Olsen, J., Ritchie, S., Valentine, KD, Van 't Veer, A., & Bakker, M. (2021). Preregistration of secondary data
  analysis: A template and tutorial. Meta-Psychology, 5.
  [doi:10.15626/MP.2020.2625](https://doi.org/10.15626/MP.2020.2625).
