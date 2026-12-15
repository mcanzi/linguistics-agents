# How does word frequency predict reaction time?

This teaching project uses lexical_decision from Massimiliano Canzi's simling 0.2.0 (MIT).
The CSV comes from `write.csv(simling::lexical_decision, row.names = FALSE)`.
All observations are simulated. P01 is a training participant only for this exercise. Compare the exclusion counts before the estimates. The absolute tolerance of 0.00001 allows small numerical differences in the model table.

## Example conversation

Researcher asks, “How does word frequency predict reaction time?”

Agent asks, “The exercise designates P01 as a training participant. Which observations belong in the model?”

Researcher answers, “Exclude P01 and fit crossed participant and word effects.”

## Running the study

Use R 4.6.2 with renv and Quarto 1.10.19. From the project folder run
`python3 tools/workflow.py reproduce`. Read the steps and result IDs in `study.json`.
Compare the report with `paper.md` and the tables in `output/`.
In a separate copy change one reported value and rerun. Identify the first difference.
