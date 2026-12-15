# How does vowel duration vary with final consonant voicing?

This teaching project uses vowel_duration from Massimiliano Canzi's simling 0.2.0 (MIT). The CSV comes from
`write.csv(simling::vowel_duration, row.names = FALSE)`. All observations are simulated. The intervals concatenate
simulated values in row order. Praat 6.4.67 measured their lengths. Put praat on PATH.

## Example conversation

Researcher asks, “How does vowel duration vary with final consonant voicing?”

Agent asks, “Weight every token equally or give each speaker equal weight?”

Researcher answers, “Average the paired differences across speakers.”

## Running the study

Use R 4.6.2 with renv and Quarto 1.10.19. From the project folder run
`python3 tools/workflow.py reproduce`. Read the steps and result IDs in `study.json`.
The two R examples share a lockfile. If renv reports that the project is out of sync, check
`renv::status()` in the restored project. This study leaves lme4 and its dependencies unused.
Investigate any missing packages or version differences separately.
Compare the report with `paper.md` and the tables in `output/`.
In a separate copy change one reported value and rerun. Identify the first difference.
