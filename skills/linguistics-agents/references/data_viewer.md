# EyeLink Data Viewer exports

The table applies the EyeLink Data Viewer manual (version 1.8.221) to the constructed sequence in
[reading measures](reading_measures.md#reading-measures). It assumes `IA_ID` increases in reading order.
For recording quality see [validation and regions](eye_tracking.md).

The report includes events in the active interest period (§6.8.3). The “Trimmed Spanned Fixation Duration”
setting can shorten fixations at its boundaries (§6.8.3). An unassigned fixation can split a run (§6.8.3).
“Use Nearest Interest Area for Outlier Fixations” assigns it to the nearest area (§6.8.3).

| Report field | Expected value and check |
|---|---|
| `IA_SKIP`, `IA_FIRST_FIX_PROGRESSIVE` | Expect 0 and 1. The target received a first-pass fixation before any higher ID (§6.8.2, pp. 65, 68). |
| `IA_FIRST_FIXATION_DURATION`, `IA_FIRST_RUN_DWELL_TIME` | Expect 180 and 300 ms. The first visit can follow a skip, as for area 4 in §6.8.3.2. |
| `IA_FIRST_RUN_FIXATION_COUNT` | Expect 2. The first run has two fixations (§6.8.2, p. 65). |
| `IA_REGRESSION_PATH_DURATION`, `IA_SELECTIVE_REGRESSION_PATH_DURATION` | Expect 550 and 400 ms. Only the former includes the 150 ms on earlier text (§6.8.3.2). |
| `IA_DWELL_TIME`, `IA_FIXATION_COUNT`, `IA_RUN_COUNT` | Expect 490 ms across four fixations in three visits (§6.8.2, pp. 65–67). |
| `IA_SECOND_FIXATION_DURATION`, `IA_SECOND_RUN_DWELL_TIME` | Expect 120 and 100 ms. The second visit alone misses the final 90 ms of rereading (§6.8.2, p. 67). |
| `IA_REGRESSION_IN`, `IA_REGRESSION_OUT`, `IA_REGRESSION_OUT_FULL` | All three flags are 1. If the only backward exit occurred after visiting a higher ID, the two exit flags would be 0 and 1 (§6.8.2, pp. 66–67). |

For a second constructed example, suppose the reader fixates areas 1, 3, 2 and 4 in that order.
Area 2 was skipped on first pass (`IA_SKIP` = 1, §6.8.2, p. 68). Its first fixation came after a higher
ID (`IA_FIRST_FIX_PROGRESSIVE` = 0, §6.8.2, p. 65). The move from 3 to 2 was a regression
(`IA_REGRESSION_IN` = 1, §6.8.2, p. 66). A complete skip would give `IA_FIXATION_COUNT` = 0
(§6.8.3.2, area 5).

## Technical documentation

- SR Research Ltd. EyeLink Data Viewer User’s Manual, document version 1.8.221, §§6.8.2–6.8.3, pp. 65–72. See §6.8.3.2
  for the worked regression example.
