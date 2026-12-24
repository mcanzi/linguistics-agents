# Pupil preprocessing

For [trial events](pupillometry.md#trial-events), record stimulus onset and offset and
the timing of the response (Winn et al., 2018, p. 14). Report the processing steps
and [data loss](eye_tracking.md#data-loss) (Dunn et al., 2024, A11–A12).

## From samples to trials

1. Recode the tracker's [missing values](missing_data.md), such as zero on an EyeLink,
   before analysis (Mathôt & Vilotijević, 2023, p. 3062). A partially closed eyelid
   can leave a numerical reading even when the estimate is wrong
   (Mathôt & Vilotijević, 2023, p. 3062).
2. Look for a steep fall before a gap and a steep rise afterwards (Mathôt et al.,
   2018, p. 96). Mathôt and Vilotijević (2023, p. 3063) describe a detector that
   adds a margin of 10 ms on either side of a blink by default and skips reconstruction
   for blinks longer than 500 ms. Other trackers may need different settings
   (Mathôt & Vilotijević, 2023, p. 3067).
3. Their cubic spline uses four equally spaced points around the blink
   (Mathôt & Vilotijević, 2023, Figure 4a and p. 3063). If either outer point is
   unavailable, their algorithm joins the inner pair with a straight line
   (Mathôt & Vilotijević, 2023, Figure 4b and p. 3063).
   Discard traces where interpolation over extensive gaps leaves a flat line
   (Winn et al., 2018, p. 15).
4. Reconstruct blinks before reducing the sampling rate (Mathôt & Vilotijević, 2023,
   p. 3064). Estimating maximum constriction velocity requires finer time resolution
   than comparing mean pupil sizes (Mathôt & Vilotijević, 2023, p. 3063).
5. For a conversion to millimetres, Mathôt and Vilotijević (2023, pp. 3064–3065)
   fitted a curve to their tracker's readings of printed circles of known diameter.

## Baseline and exclusions

Choose a baseline unaffected by the manipulation and subtract its mean from each
subsequent measurement on that trial (Mathôt & Vilotijević, 2023, p. 3065).
Check whether conditions already differ at baseline before interpreting a difference
in peaks (Winn et al., 2018, pp. 18–19). Regression to the mean can produce a
negative correlation between baseline and subsequent change (Mathôt & Vilotijević,
2023, p. 3066).

- For each participant, pool conditions to plot overlapping traces and a baseline
  histogram (Mathôt & Vilotijević, 2023, Figure 7 and p. 3066).
- Compare blink rates and gaze across conditions and report systematic differences
  (Mathôt & Vilotijević, 2023, pp. 3067–3068, Figures 8–9).
- Apply the same trial exclusion rules without seeing condition labels (Winn et al.,
  2018, p. 20). Report how many participants you excluded and why
  (Mathôt & Vilotijević, 2023, p. 3069).

### Diagnosing an early difference

Compare raw and corrected curves if an apparent effect starts within about 220 ms of
the proposed cause (Mathôt et al., 2018, recommendations 3–4). In their simulation,
two blinks at baseline reversed the direction of the mean difference after division
(Mathôt et al., 2018, Figure 1). Even subtraction exaggerated the difference in
their recorded data (Mathôt et al., 2018, Figure 3).

| How were extreme baselines identified? | Source |
|---|---|
| Plot baseline frequencies on a log count scale to see rare values. | Mathôt et al. (2018, Figure 4) |
| Choose a lower limit from the histogram and exclude trials below it. | Mathôt et al. (2018, recommendation 5) |
| In a later experiment the authors excluded trials more than two standard deviations from each participant's mean in either direction. | Mathôt & Vilotijević (2023, p. 3068) |

## Worked example

Do equal mean pupil diameters imply equal changes from baseline? Suppose the mean diameter in the scoring interval is
4.5 mm on both trials. The baseline means are 4.0 and 4.3 mm.

| Quantity | First trial | Second trial |
|---|---|---|
| Mean diameter during scoring | 4.5 mm | 4.5 mm |
| Change from baseline | 0.5 mm | 0.2 mm |

### Checks and reporting

The first trial exceeds the second by 0.3 mm after subtraction. The whole difference
comes from baseline. For unexpected baseline patterns, inspect the raw trials
(Winn et al., 2018, p. 15).

## Sources

- [Dunn et al. (2024)](eye_tracking.md#sources)
- [Winn et al. (2018)](pupillometry.md#sources)
- [Mathôt & Vilotijević (2023)](pupillometry.md#sources)
- Mathôt, S., Fabius, J., Van Heusden, E., & Van der Stigchel, S. (2018). Safe and sensible preprocessing and baseline
  correction of pupil-size data. Behavior Research Methods, 50(1), 94–106.
  [doi:10.3758/s13428-017-1007-2](https://doi.org/10.3758/s13428-017-1007-2)
