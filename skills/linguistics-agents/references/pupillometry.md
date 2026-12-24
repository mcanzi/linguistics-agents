# Cognitive pupillometry

This guide covers pupil responses to individual events. In studies of sustained arousal,
the [baseline](pupil_preprocessing.md#baseline-and-exclusions) itself can be the outcome
(Mathôt & Vilotijević, 2023, p. 3056).

## Dilation and effort

Two listeners can identify the same proportion of words with different amounts of effort
(Winn et al., 2018, p. 2). Small dilations occur both when listening is easy and when
listeners give up (Winn et al., 2018, pp. 2 and 5). Avoid conditions in which listeners
understand very little (Winn et al., 2018, p. 26).

For sentence perception, Winn et al. (2018, pp. 7–8 and 26) suggest starting with 20 to
25 trials per condition and allowing more for subtle differences. See [power](power.md).
Mix conditions or alternate short blocks within a session to limit differences in alertness
between conditions (Winn et al., 2018, pp. 10–11). When comparing age groups, use a
control task to measure how far each listener's pupils can dilate and constrict
(Winn et al., 2018, p. 11).

## Trial events

Record stimulus onset and offset, response time and both gaze coordinates with the pupil
samples (Winn et al., 2018, p. 14). Mark the start and end of each interval of interest
in the tracker file (Mathôt & Vilotijević, 2023, p. 3061).

- For an isolated event, allow 2 to 3 seconds without another event and at least 3 seconds
  between trials as a starting point (Mathôt & Vilotijević, 2023, p. 3059).
- Delay the response cue until after the measurement interval when possible
  (Mathôt & Vilotijević, 2023, pp. 3059–3060). Faster key presses on easy trials can
  produce an earlier dilation that mimics a processing difference (Mathôt & Vilotijević,
  2023, pp. 3059–3060).
- In speech perception tests with background noise, a wait of 4 to 6 seconds
  after the listener finishes speaking usually suffices (Winn et al., 2018, p. 7). For unfamiliar tasks,
  pilot longer recordings and check when the mean trace returns to baseline
  (Winn et al., 2018, p. 7).
- For sentences of different lengths, time the traces from sentence onset to examine the
  initial rise or from sentence end to examine recovery (Winn et al., 2018, pp. 19–20,
  Figure 8). For lexical competition, another option is to use target word onset
  (Winn et al., 2018, p. 22).

## Recording conditions

Keep the display steady during the listening task (Winn et al., 2018, pp. 9 and 26).
Even with equal mean luminance, contrast, colour, movement and the distribution of light
across a picture can affect pupil size (Mathôt & Vilotijević, 2023, p. 3058).
A change in sound intensity can also affect pupil size (Mathôt & Vilotijević, 2023, p. 3058).

Use moderate lighting and avoid a bright display in a dark room (Mathôt & Vilotijević,
2023, pp. 3060–3061). For exact measurements, record illuminance in lux at head position
facing the screen and display luminance in cd/m² (Mathôt & Vilotijević, 2023, p. 3060).

Match gaze position across conditions as closely as the task allows (Mathôt & Vilotijević,
2023, p. 3059). Looking away from the camera can make the pupil appear smaller
(Mathôt & Vilotijević, 2023, p. 3058). The pupil can also constrict after an eye movement
(Mathôt & Vilotijević, 2023, p. 3059). See [recording and validation](eye_tracking.md#recording-and-validation)
and [pupil preprocessing](pupil_preprocessing.md).

## Testing the prediction

- For a [predicted interval](preregistration.md#linking-a-prediction-to-a-decision), test
  the mean change per trial and plot the full time course with event markers
  (Mathôt & Vilotijević, 2023, p. 3070 and Figure 12).
- Requiring 200 consecutive milliseconds of p values below .05 gives no formal correction
  for multiple tests (Mathôt & Vilotijević, 2023, pp. 3069–3070). A cluster permutation
  test can assess whether a run is unusually long under the null hypothesis
  (Mathôt & Vilotijević, 2023, p. 3071).
- In their fourfold [cross-validation](prediction.md) example, Mathôt and Vilotijević
  (2023, Figure 11) select a time point on training trials and extract pupil size at
  that time from the held out trials. They fit one [mixed model](mixed_models.md)
  to the combined measurements, which can come from different times across folds
  (Mathôt & Vilotijević, 2023, pp. 3071–3072).

## Sources

- Mathôt, S., & Vilotijević, A. (2023). Methods in cognitive pupillometry: Design, preprocessing, and
  statistical analysis. Behavior Research Methods, 55(6), 3055–3077.
  [doi:10.3758/s13428-022-01957-7](https://doi.org/10.3758/s13428-022-01957-7)
- Winn, M. B., Wendt, D., Koelewijn, T., & Kuchinsky, S. E. (2018). Best practices and advice for using pupillometry to
  measure listening effort: An introduction for those who want to get started. Trends in Hearing, 22, 1–32.
  [doi:10.1177/2331216518800869](https://doi.org/10.1177/2331216518800869).
