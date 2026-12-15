# Preregistration

Ask for the frozen registration, its date and the version that applied when collection started.
If none exists, describe the analysis as unregistered. Keep a prospective plan separate from decisions made
after viewing outcomes. Never backdate a decision.

For each hypothesis copy a row into `preregistration.csv` using `assets/preregistration.csv`. Give the direction,
outcome, unit, contrast, analysis file and result ID. Link the registration and use the same ID in `study.json`.
Record the recruitment target and stopping rule, eligibility and exclusions, transformations, random effects,
order of model simplification, missing data rules and multiple comparison family in the plan.
Use [power.md](power.md) for design simulations.

Before fitting, compare the code against the registered plan. Report discrepancies to the researcher. Preserve
the original specification. Log each agreed departure in `decisions.md` with the reason, alternatives and what
was already known. Include a reference to that decision in the deviation field. For an unchanged analysis write
“none”. For a hypothesis that could not be tested, record the reason.

At submission reconcile all registered hypotheses with the manuscript, including null findings and abandoned
analyses. Identify exploratory analyses separately. When feasible, reproduce the original and revised analyses
and show how the conclusion depends on the change.
