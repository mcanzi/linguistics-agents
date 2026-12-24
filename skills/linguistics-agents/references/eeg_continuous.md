# Frequency, single trial and continuous EEG analyses

See also [EEG recording and processing](eeg.md).

## Choosing an analysis

| Question | Analysis | Source |
|---|---|---|
| How does mean voltage vary over time after an event? | [Event-related potentials](erp_analysis.md) | Keil et al. (2022, §1.2) |
| How does trial amplitude vary with a continuous predictor? | [Single trial regression](#single-trials) | Frömer et al. (2018, table 1) |
| How does power at a given frequency change over time? | [Time and frequency analysis](#frequency-analysis) | Keil et al. (2022, §3.2) |
| How well do speech features predict EEG? | [Forward model](#continuous-stimuli) | Crosse et al. (2021, figure 1) |

## Single trials

A [mixed model](mixed_models.md) of individual trials can account for variation across participants and items
when artefact rejection leaves unequal trial counts (Frömer et al., 2018, pp. 2–3, 13). Frömer et al. (2018,
pp. 1, 4–5) kept epochs in recording order to match them to behavioural records.

For a planned test, choose sites and time windows [independently of the test statistic under the null
hypothesis](erp_analysis.md#choosing-electrodes-and-time-windows)
([Kriegeskorte et al., 2009, figure 4](prediction.md#sources)). Overlapping components can contribute to
the same amplitude measure (Frömer et al., 2018, p. 13).

## Frequency analysis

A single deflection can produce as much power at a frequency as a series of smaller oscillations
(Keil et al., 2022, §1.3). When reporting band power, show the full spectrum and explain how you handled
the aperiodic background (Keil et al., 2022, §3.1.2). Justify the band limits for the population and task
(Keil et al., 2022, §2.2 and table 2).

- Longer windows give finer frequency resolution at the cost of temporal resolution (Keil et al., 2022, §2.3).
  A 2 s window gives Fourier bins 0.5 Hz apart before zero padding (Keil et al., 2022, §1.3.2).
- Inspect the signal and spectrum before and after artefact correction (Keil et al., 2022, §2.5).
  Blinks affect many frequencies, and muscle activity can contribute substantial power above 20 Hz
  (Keil et al., 2022, §§2.5.1 and 2.5.4).
- Report whether you transformed individual trials or their average (Keil et al., 2022, table 3).
  If using a baseline, allow for temporal smoothing so that neither edge artefacts nor the response to the
  stimulus enters it (Keil et al., 2022, §3.2.6).
- For phase locking, match trial counts across conditions or explain how the estimator handles unequal counts
  (Keil et al., 2022, §3.3.1 and table 4).
- Define regions of interest across electrodes, times and frequencies in advance and correct for multiple
  tests when comparing several regions (Keil et al., 2022, §4.1.1).

## Continuous stimuli

A forward model predicts EEG from features such as the speech envelope at a range of delays
(Crosse et al., 2021, figure 1 and box 2).

1. Crosse et al. (2021, p. 4) suggest a minimum of 10 to 20 minutes per condition for many designs, with more
   data for large models or rare features. A comprehension task can keep attention on the content (Crosse et
   al., 2021, p. 5).
2. Where possible, use common preprocessing settings based on the noisiest group (Crosse et al., 2021, p. 5).
   Filter continuous recordings before segmentation and separately recorded trials individually
   (Crosse et al., 2021, p. 7).
3. Tune the ridge penalty by cross-validation on contiguous segments of training data and evaluate the fit
   on a [separate test set](prediction.md) (Crosse et al., 2021, pp. 12–13).
4. Adjacent samples violate the independence assumption of the usual correlation test (Crosse et al., 2021,
   p. 14). With enough trials, estimate chance performance by randomly pairing stimuli and EEG across trials
   (Crosse et al., 2021, pp. 14–15).
5. To estimate how much phonetic features add to a spectrogram, compare prediction scores with and without
   those features (Crosse et al., 2021, p. 16 and figure 3).
6. Check prediction on new data before interpreting forward model weights (Crosse et al., 2021, pp. 17–18).
   Differences in scaling can mimic group differences in those weights (Crosse et al., 2021, figure 5).

## Sources

- Crosse, M. J., Zuk, N. J., Di Liberto, G. M., Nidiffer, A. R., Molholm, S., & Lalor, E. C. (2021). Linear modeling of
  neurophysiological responses to speech and other continuous stimuli: Methodological considerations for applied
  research. Frontiers in Neuroscience, 15, 705621.
  [doi:10.3389/fnins.2021.705621](https://doi.org/10.3389/fnins.2021.705621).
- Frömer, R., Maier, M., & Abdel Rahman, R. (2018). Group-level EEG-processing pipeline for flexible single trial-based
  analyses including linear mixed models. Frontiers in Neuroscience, 12, 48.
  [doi:10.3389/fnins.2018.00048](https://doi.org/10.3389/fnins.2018.00048).
- Keil, A., Bernat, E. M., Cohen, M. X., Ding, M., Fabiani, M., Gratton, G., Kappenman, E. S., Maris, E., Mathewson,
  K. E., Ward, R. T., & Weisz, N. (2022). Recommendations and publication guidelines for studies using frequency domain
  and time-frequency domain analyses of neural time series. Psychophysiology, 59(5), e14052.
  [doi:10.1111/psyp.14052](https://doi.org/10.1111/psyp.14052).
