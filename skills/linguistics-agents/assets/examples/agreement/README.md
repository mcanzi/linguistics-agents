# Pitch accent agreement

We exported the simulated data from Massimiliano Canzi's simling 0.2.0 (MIT) with
`write.csv(simling::tobi_agreement, row.names = FALSE)`. The rule marks only the first
word of each utterance as accented. Comparing the rule with the two simulated coders requires no model or
external service.

## Example conversation

The researcher asks, “How often does an automatic accent rule agree with two simulated coders?”

The agent asks, “Should we compare the exact pitch accent labels or just whether each word has an accent?”

The researcher replies, “Compare accent presence by speaking style.”

## Running the study

Use uv and Python 3.9 or later.

Review the steps and result IDs in `study.json`. From the project folder, run
`Rscript --vanilla tools/run.R workflow reproduce`.

`analysis/01_agreement.py` reads `data/raw/tobi_agreement.csv`. The dictionary in `data/data-dict.yaml`
describes the simulated labels. The function in `src/agreement.py` counts matches for each pair.
Compare the counts in `output/agreement.csv` with the rates in `paper/paper.md` and `figures/agreement.svg`.

In a copy of the project, change one reported value. Run `reproduce` again and find the first difference.
