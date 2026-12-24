# Eye tracking

An eye tracker measures eye movement or gaze direction over time (Dunn et al., 2024,
p. 4352). See [reading studies](reading_studies.md), [visual world studies](visual_world.md),
[EyeLink Data Viewer](data_viewer.md) and [pupillometry](pupillometry.md).

## Recording and validation

Dunn et al. (2024, Table 1) list the following reporting items.

| What to report | Checklist item |
|---|---|
| Tracker manufacturer and model | A1 |
| Software and firmware versions, including stimulus presentation and analysis | A2 |
| Tracking technology and native signal | A3 |
| Native sampling frequency and any irregular sampling | A4 |
| Restrictions on head movement | A5 |
| Which eyes were recorded | A6 |
| Recorded parameters, units, reference frame, origin and axis directions where needed | A7 |
| Lighting | A8 |
| Calibration method, target appearance, positions, timing and participant task, or absence of calibration | A9 |
| Validation procedure, acceptance criteria, drift checks and criteria for recalibration | A9 |
| Estimated measurement uncertainty | A10 |
| Processing steps from native signals to analysed measures, including resampling | A11 and A4 |
| Data loss | A12 |
| Relevant signal latencies for studies of eye movement dynamics | B1 |
| Display dimensions and viewing distance for screen coordinates | C1 |

Peak saccade velocity usually depends more on sampling frequency than fixation duration
does (Dunn et al., 2024, A4). Interpreting positions in pixels also requires the screen
resolution (Niehorster et al., 2026, Appendix A).

For a gaze-contingent display, include delays from both the tracker and the display system
(Dunn et al., 2024, B1). Differences in latency can complicate synchronisation with
[EEG](eeg.md#recording-and-synchronisation) (Dunn et al., 2024, B1).
See [timing checks](experiment_software.md#checking-the-equipment).

## Data quality

Estimate quality for every recording in the analysis and describe how you obtained each
measure (Niehorster et al., 2026, p. 15).

- Calibration establishes the mapping to gaze position and validation checks its accuracy
  (Niehorster et al., 2026, p. 5, note 2). For analyses of where people look, report accuracy
  even if the tracker needs no calibration (Niehorster et al., 2026, pp. 15–16).
- For a participant who can follow instructions, consider validation targets across the
  range of expected gaze positions (Niehorster et al., 2026, pp. 13–14).
  The offset between mean recorded gaze and the target estimates inaccuracy if the
  participant fixated the target (Niehorster et al., 2026, pp. 5–7).
- During fixation, the standard deviation of gaze position measures spatial spread
  (Niehorster et al., 2026, Equation 4). The root mean square distance between successive
  samples measures fluctuations from sample to sample (Niehorster et al., 2026, Equation 2).
- Where quality may differ, report it separately by group or condition (Niehorster et al.,
  2026, p. 16). For example, differences in precision and data loss between age groups can
  produce differences in estimated fixation duration even if looking behaviour is the same
  (Niehorster et al., 2026, pp. 2–3).

### Data loss

At a fixed sampling rate, count missing samples and those discarded during analysis as
a percentage of expected samples (Dunn et al., 2024, A12). If a tracker omits samples,
dividing the number flagged as invalid by the number received underestimates loss
(Niehorster et al., 2026, Equations 6–7).
For example, 225 usable samples in one second at 250 Hz means 10% loss (Dunn et al.,
2024, A12). For variable sampling rates, report the effective frequency, the number of
valid samples per second (Niehorster et al., 2026, Equation 8 and p. 16).

## From samples to regions

Describe how you treated gaps, filtered the signal and detected eye movements
(Dunn et al., 2024, A11). The size of an area of interest limits how much offset is
acceptable (Niehorster et al., 2026, p. 2). For a reading study you can set a maximum
offset in advance for the planned regions (Niehorster et al., 2026, p. 15).

Match ordered fixations to regions on each reading trial
([Schotter & Dillon, 2025, pp. 17–18](reading_measures.md#sources)).
One convention includes the space before each word in its region (Schotter & Dillon,
2025, p. 8). Justify duration cutoffs and rules for merging fixations (Schotter & Dillon,
2025, pp. 15–17). See [skips and data loss](reading_measures.md#skips-and-data-loss).

## Sources

- Dunn, M. J., Alexander, R. G., Amiebenomo, O. M., Arblaster, G., Atan, D., Erichsen, J. T., Ettinger, U., Giardini,
  M. E., Gilchrist, I. D., Hamilton, R., Hessels, R. S., Hodgins, S., Hooge, I. T. C., Jackson, B. S., Lee, H.,
  Macknik, S. L., Martinez-Conde, S., Mcilreavy, L., Muratori, L. M., Niehorster, D. C., Nyström, M., Otero-Millan,
  J., Schlüssel, M. M., Self, J. E., Singh, T., Smyrnis, N., & Sprenger, A. (2024). Minimal reporting guideline for
  research involving eye tracking (2023 edition). Behavior Research Methods, 56(5), 4351–4357.
  [doi:10.3758/s13428-023-02187-1](https://doi.org/10.3758/s13428-023-02187-1)
- Niehorster, D. C., Nyström, M., Hessels, R. S., Benjamins, J. S., Andersson, R., & Hooge, I. T. C. (2026). The
  fundamentals of eye tracking, Part 7: Determining data quality. Behavior Research Methods, 58(7), 183.
  [doi:10.3758/s13428-026-03039-4](https://doi.org/10.3758/s13428-026-03039-4).
