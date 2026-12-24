# EEG recording and processing

For event-related potentials (ERPs), average epochs relative to the event of interest,
such as a stimulus or a response (Kappenman et al., 2021, §2.4 and Table 1).
For [amplitude and latency](erp_analysis.md) and [other EEG analyses](eeg_continuous.md)
see the separate guides.

## Planning the recording

In the ERP CORE word pair task, participants judged whether a target word was semantically
related to the preceding word (Kappenman et al., 2021, §2.2 and Figure 1D).
The researchers retained 39 of 40 participants for the N400 (Kappenman et al., 2021,
§2.1 and Table 1).

| Decision | N400 example | Kappenman et al. (2021) |
|---|---|---|
| Event | Visual target word onset | Figure 1D and Table 1 |
| Difference wave | Unrelated minus related | Figure 2 |
| Epoch | −200 to 800 ms | Table 1 |
| Baseline | −200 to 0 ms | Table 1 |
| Site | CPz | Table 1 |
| Recommended measurement window | 300 to 500 ms | Table 2 |

Kappenman et al. (2021, §2.6.1) recommend the sites in Table 1 for future studies using
the same tasks. Their suggested windows assume the same or similar tasks and a
similar population (Kappenman et al., 2021, §2.6.2).
For other designs see [choosing sites and windows](erp_analysis.md#choosing-electrodes-and-time-windows).

## Recording and synchronisation

- In ERP CORE the researchers recorded from 30 scalp electrodes at 1024 Hz and measured
  eye movements using electrodes near the eyes (Kappenman et al., 2021, §2.3).
  They shifted event codes to account for the monitor delay (Kappenman et al., 2021, §2.4).
- A constant shift leaves the variation in delays unchanged. Even 10 ms of variation in
  [trigger timing](experiment_software.md#timing) can affect brief components
  ([Bridges et al., 2020, p. 4](experiment_software.md#sources)).
- For simultaneous [eye tracking](eye_tracking.md#recording-and-validation), report the
  latencies relevant to the design, since differences between systems complicate
  synchronisation ([Dunn et al., 2024, B1](eye_tracking.md#sources)).

## Processing and artefacts

Record the steps and software versions that led to each result
([Sandve et al., 2013, rule 1](reproducibility.md#sources)).
Kappenman et al. (2021, §2.4) describe their processing of the N400 data.

- The researchers reduced the sampling rate to 256 Hz and referenced the signal to the
  average of P9 and P10 (Kappenman et al., 2021, §2.4).
  They applied a noncausal high-pass filter with a half-amplitude cutoff of 0.1 Hz
  (Kappenman et al., 2021, §2.4).
- After removing large artefacts and long breaks, they used independent component
  analysis to correct for eye movements and blinks, identifying components by their
  waveforms and scalp distributions (Kappenman et al., 2021, §2.4).
  They also used the original eye signals to exclude trials where a blink or eye
  movement during the stimulus could have interfered with perception
  (Kappenman et al., 2021, §2.4).
- They interpolated noisy channels for scalp maps and used only measured channels
  to score components (Kappenman et al., 2021, §2.4).
  They excluded incorrect responses for the N400 but retained them for the
  error-related negativity (Kappenman et al., 2021, §2.4).

## Data quality

Kappenman et al. (2021, §4) recommend reporting noise measures for comparison across studies.

- For each participant, compute the standard deviation of the averaged voltage across
  baseline time points (Kappenman et al., 2021, §2.6.4). Preparation for the stimulus
  or activity from the preceding trial can contribute to this estimate within
  conditions (Kappenman et al., 2021, §2.6.4).
- For noise during the measurement window, Kappenman et al. (2021, §2.6.4) reversed
  the sign of even trials within each condition before averaging and computing the
  standard deviation across time. This estimate includes variation in the response
  between trials (Kappenman et al., 2021, §3.4).
- The standard error across participants includes genuine differences between people
  (Kappenman et al., 2021, Figure 2 and §3.4).

## Data format

In EEG-BIDS an electrode is a contact on the skin and a channel records a voltage
difference (Pernet et al., 2019, p. 2). The [EEG specification](https://bids-specification.readthedocs.io/en/stable/modality-specific-files/electroencephalography.html)
gives the example of two electrodes for one bipolar eye movement channel.
Pernet et al. (2019, Figure 1) show the recording metadata, event times and channel
table alongside the electrode positions and their coordinate system.
Use the BIDS validator to check for missing data and incomplete metadata
(Pernet et al., 2019, p. 4).

## Sources

- [Dunn et al. (2024)](eye_tracking.md#sources)
- Kappenman, E. S., Farrens, J. L., Zhang, W., Stewart, A. X., & Luck, S. J. (2021). ERP CORE: An open resource for
  human event-related potential research. NeuroImage, 225, 117465.
  [doi:10.1016/j.neuroimage.2020.117465](https://doi.org/10.1016/j.neuroimage.2020.117465)
- Pernet, C. R., Appelhoff, S., Gorgolewski, K. J., Flandin, G., Phillips, C., Delorme, A., & Oostenveld, R. (2019).
  EEG-BIDS, an extension to the brain imaging data structure for electroencephalography. Scientific Data, 6, 103.
  [doi:10.1038/s41597-019-0104-8](https://doi.org/10.1038/s41597-019-0104-8)
