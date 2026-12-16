# How does vowel duration vary with final consonant voicing?

This teaching project uses simulated observations from Massimiliano Canzi's simling 0.2.0 (MIT).
The CSV comes from `write.csv(simling::vowel_duration, row.names = FALSE)`. We placed the intervals
end to end in row order and measured their lengths with Praat 6.4.67.

## Example conversation

Researcher asks, “How does vowel duration vary with final consonant voicing?”

Agent asks, “Weight every token equally or give each speaker equal weight?”

Researcher answers, “Average the paired differences across speakers.”

## Running the study

The reference run used R 4.6.2 with renv and Quarto 1.10.19. You can try your current R version.
If it differs, the local example warns you and continues with the same package and result checks.
Add the folder containing `praat` to `PATH`. From the project folder run
`python3 tools/workflow.py reproduce`. Read the steps and result IDs in `study.json`.
The two R examples share a lockfile. If renv reports that the project is out of sync, check
`renv::status()` in the restored project. This study leaves lme4 and its dependencies unused.
Investigate any missing packages or version differences separately.

`analysis/01_intervals.R` converts `data/raw/vowel_duration.csv` into `data/vowels.TextGrid`.
The dictionary in `data/data-dict.yaml` describes the input. Praat runs `analysis/02_measure.praat`
to write `output/intervals.csv`. Quarto renders `paper/paper.qmd` from the project root and runs
`analysis/03_duration.R` to check the measurements and write `output/speakers.csv`. Both R scripts
read the same token IDs with `R/tokens.R`. Compare the speaker differences in `figures/duration.svg`
with their mean in `paper/paper.md`.
In a separate copy change one reported value and rerun. Identify the first difference.
