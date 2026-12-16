# How often does an automatic accent rule agree with two simulated coders?

This teaching project uses simulated observations from Massimiliano Canzi's simling 0.2.0 (MIT).
The CSV comes from `write.csv(simling::tobi_agreement, row.names = FALSE)`. The rule marks only the first
word of each utterance as accented. Comparing the rule with the two simulated coders requires no model or
external service.

## Example conversation

Researcher asks, “How often does an automatic accent rule agree with two simulated coders?”

Agent asks, “Compare exact pitch accent labels or the presence of an accent?”

Researcher answers, “Compare accent presence by speaking style.”

## Running the study

Use uv and Python 3.9 or later. From the project folder run
`python3 tools/workflow.py reproduce`. Read the steps and result IDs in `study.json`.
`analysis/01_agreement.py` reads `data/raw/tobi_agreement.csv`. The dictionary in `data/data-dict.yaml`
describes the simulated labels. The function in `src/agreement.py` counts matches for each pair.
Compare the counts in `output/agreement.csv` with the rates in `paper/paper.md` and `figures/agreement.svg`.
In a separate copy change one reported value and rerun. Identify the first difference.
