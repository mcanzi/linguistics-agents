# How often does an automatic accent rule agree with two simulated coders?

This teaching project uses tobi_agreement from Massimiliano Canzi's simling 0.2.0 (MIT).
The CSV comes from `write.csv(simling::tobi_agreement, row.names = FALSE)`.
All observations are simulated. The rule marks the first word of each utterance as accented. Both coders are simulated. No model or external service is needed.

## Example conversation

Researcher asks, “How often does an automatic accent rule agree with two simulated coders?”

Agent asks, “Compare exact pitch accent labels or the presence of an accent?”

Researcher answers, “Compare accent presence by speaking style.”

## Running the study

Use uv and Python 3.9 or later. From the project folder run
`python3 tools/workflow.py reproduce`. Read the steps and result IDs in `study.json`.
Compare the report with `paper.md` and the tables in `output/`.
In a separate copy change one reported value and rerun. Identify the first difference.
