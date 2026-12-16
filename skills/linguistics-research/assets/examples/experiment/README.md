# How does word frequency predict reaction time?

This teaching project uses simulated observations from Massimiliano Canzi's simling 0.2.0 (MIT).
The CSV comes from `write.csv(simling::lexical_decision, row.names = FALSE)`. We treat P01 as a training
participant only for this exercise. Check the exclusion counts before comparing estimates.
The absolute tolerance of 0.00001 allows
small numerical differences in the model and sensitivity tables.

## Example conversation

Researcher asks, “How does word frequency predict reaction time?”

Agent asks, “The exercise designates P01 as a training participant. Which observations belong in the model?”

Researcher answers, “Exclude P01 and fit crossed participant and word effects.”

Agent asks, “Shall I also fit the same model with P01 to see how much the exclusion affects the estimate?”

Researcher answers, “Yes. Keep the first fit as the primary analysis.”

## Running the study

The reference run used R 4.6.2 with renv and Quarto 1.10.19. You can try your current R version.
If it differs, the local example warns you and continues with the same package and result checks.
From the project folder run
`python3 tools/workflow.py reproduce`. Read the steps and result IDs in `study.json`.
`paper/paper.qmd` runs `analysis/01_models.R` from the project root and renders `paper/paper.md`.
The script reads `data/raw/lexical_decision.csv`, described in `data/data-dict.yaml`, and uses
`R/bars.R` to draw `figures/sensitivity.svg`.
Compare the two rows of `output/sensitivity.csv`. Does including P01 change the direction of the estimate?
In a separate copy swap the two percentages in `paper/paper.md` and run `python3 tools/workflow.py check`.
The report should name both affected claims. The links in `study.json` specify the rows and rounding to check.
