# Preregistration

Ask for the frozen registration, its date and the version that applied when collection started.
If none exists, describe the analysis as unregistered. Keep a prospective plan separate from decisions made
after viewing outcomes. Never backdate a decision.

Add one row per hypothesis to `preregistration.csv`. Give the direction, outcome, unit, contrast,
analysis file and result ID. Link the registration and use stable IDs throughout.
Record the recruitment target and stopping rule, eligibility and exclusions, transformations, random effects,
order of model simplification, missing data rules and multiple comparison family in the plan.
Use [power.md](power.md) for design simulations.

Before fitting, compare the code against the registered plan. Report discrepancies to the researcher. Preserve
the original specification. Log each agreed departure in `decisions.md` with the reason, alternatives and what
was already known. Include a reference to that decision in the deviation field. For an unchanged analysis write
“none” and leave `decision_date` empty. For a hypothesis that could not be tested, leave `result_id` empty and
give the reason in `deviation`. For each departure or untested hypothesis, put the decision date and hypothesis
ID together on the corresponding line of `decisions.md`. Use dates of the form `YYYY-MM-DD`.

## Linking a prediction to a decision

Write out what would count as support before choosing the tests. For example, would a
difference in any of four [reading measures](eye_tracking.md#reading-measures) count, or
does the prediction concern gaze duration on the target alone? Name the regions, measures
and contrasts that can support the claim. Include the same rule in the simulation
(von der Malsburg & Angele, 2017, Discussion, [sources](eye_tracking.md#sources)).

For time series, state how the event, baseline and scoring interval were chosen. If using a
published [ERP window](eeg.md#a-word-pair-experiment), identify the independent task and
population that justify it (Kappenman et al., 2021, section 2.6.2, [sources](eeg.md#sources)).
Record separately any later search for a different interval.

## Checking coverage

Compare the IDs in the register to an independent list from the frozen registration. Check for omissions,
duplicates and unexpected IDs. Trace each hypothesis to its analysis, result or dated explanation.
For a restricted register, reconcile it locally and keep it out of the archive. The researcher checks
the predictions, the analysis code and the reasons for any changes against the registration itself.

At submission reconcile all registered hypotheses with the manuscript, including null findings and abandoned
analyses. Identify exploratory analyses separately. When feasible, reproduce the original and revised analyses
and show how the conclusion depends on the change.

### With project tools

Use the [template](../assets/preregistration.csv). With permission to share it, include
`preregistration.csv` in `files` in `study.json`. Copy the original IDs into `"hypotheses": ["H1", "H2"]`.
Run `python3 tools/workflow.py check` to check IDs, row completeness, result links and dated decisions.
