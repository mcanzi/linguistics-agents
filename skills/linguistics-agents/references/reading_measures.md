# Reading measures

For a local measure, match the ordered fixations to regions on each trial
(Schotter & Dillon, 2025, pp. 17–18). See [reading studies](reading_studies.md) for design and
[EyeLink Data Viewer](data_viewer.md) for export fields.
For a whole passage, reading rate is the word count divided by the minutes from presentation to completion
(Schotter & Dillon, 2025, p. 21).

## Fixation sequence

The first five durations below require a fixation on the target before the reader reaches a later
region (Schotter & Dillon, 2025, pp. 18–19). A later return after a first-pass skip contributes to
total viewing time (Schotter & Dillon, 2025, p. 19).

In this constructed example the reader fixates the target for 180 and 120 ms on first pass, returns
to an earlier word for 150 ms, fixates the target for 100 ms, then fixates the next
word and returns directly to the target for 90 ms.

| Measure | Rule | Example | Source |
|---|---|---|---|
| First fixation duration | First fixation on the target | 180 ms | von der Malsburg & Angele (2017, p. 120) |
| Single fixation duration | Exactly one fixation on the first pass | Ineligible | von der Malsburg & Angele (2017, p. 120) |
| Gaze duration | Target fixations until the first exit in either direction | 300 ms | von der Malsburg & Angele (2017, p. 120) |
| Go-past time (regression path duration) | All fixations from first entry until, but excluding, the first fixation on a later region | 550 ms | Schotter & Dillon (2025, p. 19) |
| Selective regression path duration (right bounded reading time) | Only target fixations over that same interval | 400 ms | Schotter & Dillon (2025, p. 19) |
| Total viewing time | Every target fixation across visits | 490 ms | von der Malsburg & Angele (2017, p. 120) |
| Rereading time | Target fixations after the first exit | 190 ms | Schotter & Dillon (2025, p. 19) |
| Fixation count | All target fixations across visits | 4 | Schotter & Dillon (2025, p. 19) |

The move to the earlier word is a regression out (Schotter & Dillon, 2025, p. 20).
Only the 90 ms return counts as a regression in under the strict definition because the immediately
preceding fixation was on a later word (Schotter & Dillon, 2025, p. 20).

## Skips and data loss

- Count a first-pass skip if the reader fixates any later region before the target or never fixates the target
  (Schotter & Dillon, 2025, p. 18). Only the latter is a complete skip (Schotter & Dillon, 2025, p. 18).
  The simulations in von der Malsburg and Angele (2017, p. 121) assumed at least one target fixation.
- After a first-pass skip, a direct return from a later word still counts as a regression in
  (Schotter & Dillon, 2025, p. 20). Exclude skips when estimating the probability of a regression out
  given a first-pass fixation (Schotter & Dillon, 2025, p. 20).
- If a blink obscures the first visit, exclude durations that depend on it (Schotter & Dillon, 2025, p. 17).
  Keeping only a later visit underestimates total time (Schotter & Dillon, 2025, p. 15).
  Loss confined to that later visit can leave gaze duration intact (Schotter & Dillon, 2025, p. 15).
- Justify duration cutoffs and merging rules (Schotter & Dillon, 2025, pp. 15–17).
  Even a 50 ms fixation can reflect preview processing (Schotter & Dillon, 2025, p. 16).
  Report counts and percentages of trials excluded at each step and how losses vary across conditions
  (Schotter & Dillon, 2025, Appendix).

## Worked example

Schotter and Dillon (2025, p. 18) distinguish omitting skips from coding them as zero.
Including zeros can add a separate peak to the duration distribution (Schotter & Dillon, 2025, p. 18).

Consider four trials. The first has the 300 ms gaze duration above, the second has 200 ms, the third
is a confirmed skip and a blink obscures the fourth. The skip rate is one in three observable trials.

| Question | Calculation |
|---|---|
| How long did readers stay when they fixated the target on first pass? | (300 + 200) / 2 = 250 ms |
| How much first-pass time did the target receive per observable opportunity? | (300 + 200 + 0) / 3 ≈ 166.67 ms |

## Sources

- Schotter, E. R., & Dillon, B. (2025). A beginner’s guide to eye tracking for psycholinguistic studies of reading.
  Behavior Research Methods, 57, 68. [doi:10.3758/s13428-024-02572-4](https://doi.org/10.3758/s13428-024-02572-4)
- von der Malsburg, T., & Angele, B. (2017). False positives and other statistical errors in standard analyses of eye
  movements in reading. Journal of Memory and Language, 94, 119–133.
  [doi:10.1016/j.jml.2016.10.003](https://doi.org/10.1016/j.jml.2016.10.003)
