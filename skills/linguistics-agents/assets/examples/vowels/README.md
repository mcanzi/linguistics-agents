# Vowel duration and final consonant voicing

We exported the simulated data from Massimiliano Canzi's simling 0.2.0 (MIT) with
`write.csv(simling::vowel_duration, row.names = FALSE)`. We placed the intervals
end to end in row order and measured their lengths with Praat 6.4.67.

## Example conversation

The researcher asks, “How does vowel duration vary with final consonant voicing?”

The agent asks, “Should we give equal weight to tokens or to speakers?”

The researcher replies, “Average the paired differences across speakers.”

## Running the study

The project tools require R 4.2 or later. Follow the [package setup instructions](https://github.com/mcanzi/linguistics-agents/blob/main/skills/linguistics-agents/references/setup.md#with-project-tools).

The reference run used R 4.6.2 with renv and Quarto 1.10.19. If you use another R version locally,
the workflow warns you and continues with the same package and result checks.
Add the folder containing `praat` to `PATH`.

Review the steps and result IDs in `study.json`. From the project folder, run
`Rscript --vanilla tools/run.R workflow reproduce`.

All three examples share a lockfile. If renv reports that the project is out of sync, check
`renv::status()` in the restored project. This study leaves lme4 and its dependencies unused.
Investigate any missing packages or version differences separately.

`analysis/01_intervals.R` converts `data/raw/vowel_duration.csv` into `data/vowels.TextGrid`.
The dictionary in `data/data-dict.yaml` describes the input. Praat runs `analysis/02_measure.praat`
to write `output/intervals.csv`. Quarto renders `paper/paper.qmd` from the project root and runs
`analysis/03_duration.R` to check the measurements and write `output/speakers.csv`. Both R scripts
read the same token IDs with `R/tokens.R`. Compare the speaker differences in `figures/duration.svg`
with their mean in `paper/paper.md`.

In a copy of the project, change one reported value. Run `reproduce` again and find the first difference.
