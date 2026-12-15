# Preregistration

Ask for the frozen registration, its date and the version that applied when collection started.
If none exists, describe the analysis as unregistered. Keep a prospective plan separate from decisions made
after viewing outcomes. Never backdate a decision.

For each hypothesis add a row to `preregistration.csv` using the [template](../assets/preregistration.csv). Give the direction,
outcome, unit, contrast, analysis file and result ID. Link the registration and use the same ID in `study.json`.
Record the recruitment target and stopping rule, eligibility and exclusions, transformations, random effects,
order of model simplification, missing data rules and multiple comparison family in the plan.
Use [power.md](power.md) for design simulations.

Before fitting, compare the code against the registered plan. Report discrepancies to the researcher. Preserve
the original specification. Log each agreed departure in `decisions.md` with the reason, alternatives and what
was already known. Include a reference to that decision in the deviation field. For an unchanged analysis write
“none” and leave `decision_date` empty. For a hypothesis that could not be tested, leave `result_id` empty and
give the reason in `deviation`. For each departure or untested hypothesis, put the decision date and hypothesis
ID together on the corresponding line of `decisions.md`. Use dates of the form `YYYY-MM-DD`.

## Checking coverage

With permission to share the register, include `preregistration.csv` in `files` in `study.json`. Copy the IDs
directly from the frozen registration into a separate field such as `"hypotheses": ["H1", "H2"]`. Ask the
researcher to verify that list against the original. Deriving it from the CSV would hide omissions.

`python3 tools/workflow.py check` checks the listed CSV for repeated IDs, incomplete rows, unknown results
and deviations without dated decisions. With `hypotheses` it also reports missing and unexpected IDs.
For a restricted register, reconcile it locally and keep it out of the archive. The researcher checks
the predictions, the analysis code and the reasons for any changes against the registration itself.

At submission reconcile all registered hypotheses with the manuscript, including null findings and abandoned
analyses. Identify exploratory analyses separately. When feasible, reproduce the original and revised analyses
and show how the conclusion depends on the change.
