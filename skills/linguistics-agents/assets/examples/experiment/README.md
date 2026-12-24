# Word frequency and reaction time

We exported the simulated data from Massimiliano Canzi's simling 0.2.0 (MIT) with
`write.csv(simling::lexical_decision, row.names = FALSE)`. For this exercise, we treat P01’s
trials as training trials. Check the exclusion counts before comparing estimates.
The workflow allows an absolute difference of 0.00001 for estimates, standard errors, t values and
percentage changes. Counts and labels must match exactly.

## Example conversation

The researcher asks, “How does word frequency predict reaction time?”

The agent asks, “The exercise designates P01 as a training participant. Which observations belong in the model?”

The researcher replies, “Exclude P01 and fit crossed participant and word effects.”

The agent asks, “Shall I also fit the same model with P01 to see how much the exclusion affects the estimate?”

The researcher replies, “Yes. Keep the first fit as the primary analysis.”

## Running the study

The project tools require R 4.2 or later. Follow the [package setup instructions](https://github.com/mcanzi/linguistics-agents/blob/main/skills/linguistics-agents/references/setup.md#with-project-tools).

The reference run used R 4.6.2 with renv and Quarto 1.10.19. If you use another R version locally,
the workflow warns you and continues with the same package and result checks.

Review the steps and result IDs in `study.json`. From the project folder, run
`Rscript --vanilla tools/run.R workflow reproduce`.

`paper/paper.qmd` runs `analysis/01_models.R` from the project root and renders `paper/paper.md`.
The script reads `data/raw/lexical_decision.csv`, described in `data/data-dict.yaml`, and uses
`R/bars.R` to draw `figures/sensitivity.svg`.
Compare the two rows of `output/sensitivity.csv`. Does including P01 change the direction of the estimate?

In a copy of the project, swap the two percentages in `paper/paper.md` and run `Rscript --vanilla tools/run.R workflow check`.
The report should name both affected claims. The links in `study.json` specify the rows and rounding to check.
