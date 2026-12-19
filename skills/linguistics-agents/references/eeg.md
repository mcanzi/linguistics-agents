# EEG and event-related potentials

Start with the event, contrast and quantity to estimate. The examples below follow ERP CORE
(Kappenman et al., 2021), which tested seven components in young adults. The authors selected
sites and windows to describe established effects and guide independent studies. Check whether
the task and population match before adopting their choices.

## A word pair experiment

In the ERP CORE semantic judgement task, participants read a prime and a target and judged whether
the words were related. To plan a comparable N400 analysis, specify the following before collection
(Kappenman et al., 2021, sections 2.2 and 2.5 to 2.6, tables 1 and 2).

| Decision | ERP CORE example | Question for the new study |
|---|---|---|
| Event | Visual target onset | For speech, which acoustic landmark defines zero? |
| Contrast | Unrelated minus related | Which differences between stimuli survive subtraction? |
| Epoch | −200 to 800 ms | Does the next event fall inside the epoch? |
| Baseline | −200 to 0 ms | Could the preceding context already differ? |
| Measurement | CPz, 300 to 500 ms | What independent evidence supports the site and interval? |

Plot both condition averages and the difference. A negative difference can arise when both
condition averages are positive. Specify the subtraction order, reference, voltage units and
polarity of the vertical axis.

## Recording and synchronisation

Follow the recording description in Kappenman et al. (2021, sections 2.3 and 2.4).

- Record the amplifier, electrode layout and placement system, acquisition reference or recording
  mode, ground or feedback electrodes, resolution, sampling frequency and hardware filters.
  Identify horizontal and vertical electrooculogram (EOG) sites and how each pair is subtracted.
- Reconcile event codes with the trial log. Preserve the original codes, timestamps and any shifts.
  ERP CORE corrected a display delay. For spoken materials [measure the delay](experiments.md#timing)
  to sound onset separately. A fixed shift changes the average offset but leaves variable delays.
- For simultaneous [eye tracking](eye_tracking.md), identify the clock for each event and report
  the latency of each system (Dunn et al., 2024, item B1).

## Processing and artefacts

Describe the steps in the order applied, with software versions. The following questions come
from the ERP CORE procedure (Kappenman et al., 2021, section 2.4).

1. Which channels enter the offline reference? The authors used the mean of P9 and P10 for the
   N400 and a different reference for the N170. Record which sites were available at that step.
2. Which filters affected the continuous signal, the scores or only the plots? Give the filter
   type, direction, cutoff definition, slope and sampling rate before and after resampling.
   Check the consequences for timing. A noncausal filter can spread activity before an event
   (section 3.2, footnote 1).
3. If using independent component analysis (ICA), record the data and channels used to fit it,
   the intervals removed before fitting and the evidence for rejecting each component. ERP CORE
   inspected the time course and scalp distribution for blinks and horizontal eye movements.
4. Save the original EOG and inspect the corrected signals for residual artefacts. A blink during
   a printed target can prevent perception even if ICA removes its electrical contribution.
   Decide separately whether the participant could see the word and whether the EEG is usable.
5. Give the epoch boundaries and baseline operation. List noisy channels, how they were detected
   and whether interpolated channels entered a score. In ERP CORE interpolation affected maps
   only. A map with complete coverage can conceal missing observations at the planned site.
6. Tabulate presented and retained trials by participant and condition. Separate behavioural errors,
   response times and artefacts. Report overlapping reasons and the final number of participants
   per analysis. Retain error trials when studying responses to errors.

## Data quality

For each participant and condition, compute the standard deviation across time points in the
baseline of the averaged waveform. Report the filter and retained trial count alongside it.
An anticipatory response or overlap from a preceding trial can contribute to this measure.

To assess noise during the scoring window, Kappenman et al. (2021, sections 2.6.4 and 3.4)
inverted half the epochs within condition before averaging. Activity common to the two halves
cancels. The remaining variation includes trial differences in the response. Compare the halves
for systematic differences before interpreting this measure. An error band across participants
also includes genuine individual differences.

## Amplitude, latency and inference

- Mean voltage measures the response across an interval. A peak selects an extreme and can be
  biased away from zero even in noise. Justify any filtering used before locating peaks.
- For an isolated difference wave, specify whether latency means the peak, the point dividing
  the chosen area in half, or a fraction of peak amplitude on the rising edge. Define the
  polarity and search interval. These measures answer different questions (Kappenman et al.,
  2021, sections 2.6.5 and 3.2).
- For a planned test, choose sites and windows independently of the contrast being tested.
  For a search, describe the family of tests, threshold, adjacency, statistic and permutation
  procedure. ERP CORE summed consecutive test statistics at a selected site. A cluster result
  does not establish significance at each sample or identify exact onset. Testing the same
  difference again inside the selected window reuses the evidence (sections 2.6.1 and 2.6.2).
- Report the estimate and uncertainty for the planned contrast, any [additional comparisons](statistics.md)
  and deviations from the [registration](preregistration.md). Keep exploratory sites and windows
  identifiable for an independent test.

## Choosing electrodes and time windows

Luck and Gaspelin (2017, figures 1 and 2) randomly divided trials from one condition into
two sets. They inspected the grand averages, chose windows and sites where the sets appeared
to differ and obtained significant P1 and P2 results. The visual search introduced comparisons
that the final tests failed to count.

For the word pair experiment, record what the analyst could see when choosing the sites
and interval. Luck and Gaspelin (2017, sections on measurement bias and replication)
describe several options.

- If a comparable independent experiment exists, specify the sites and interval from that
  study. Discuss differences in presentation that could shift the response.
- A separate localiser task can identify sites and timing for each participant. Explain why
  the response should occur at the same sites and times in both tasks.
- For a collapsed localiser, average across related and unrelated words before inspecting
  the N400. Choose the sites and interval on that pooled waveform and apply the same rule
  to both conditions. Explain why the selection is independent of the contrast. Viewing
  separate condition curves first defeats the purpose.
- If the question requires searching across sites and times, specify the search and how
  the analysis corrects for multiple comparisons. If the observed difference guided the
  choice, report the finding as exploratory and test the same choices in a new experiment.

## Counting tests

An ANOVA with four factors yields 15 main effects and interactions. Luck and Gaspelin (2017,
table 2) simulated 10,000 experiments with all effects absent. At a threshold of .05,
the average rejection rate per test was 5%. At least one test was significant in 5,325
experiments.

For example, suppose the prediction concerns a difference between two groups in the N400
relatedness effect. Calculate the mean voltage for unrelated words minus that for related
words for each participant at the planned sites and compare those differences between groups.
Show both condition means so readers can see which combinations produced the difference.

List the tests that could support the claim, including any additional components or latency
measures. If scalp distribution is part of the prediction, retain the spatial comparison.
Otherwise consider averaging over a justified region. With identical weights and samples,
averaging voltages across sites and then over time gives the same mean as reversing the
order. Averaging peak amplitudes across sites can give a different result from measuring
the peak of the averaged waveform (Luck & Gaspelin, 2017, section on reducing error rates,
footnote 3).

## Data format

For EEG-BIDS, distinguish the electrodes on the participant from the recorded channels. Keep
the original recording, document the conversion and check the recording metadata, channel table,
electrode locations where available and event timings against the source (Pernet et al., 2019).

## Sources

- Kappenman, E. S., Farrens, J. L., Zhang, W., Stewart, A. X., & Luck, S. J. (2021). ERP CORE:
  An open resource for human event-related potential research. NeuroImage, 225, 117465.
  [doi:10.1016/j.neuroimage.2020.117465](https://doi.org/10.1016/j.neuroimage.2020.117465)
- Luck, S. J., & Gaspelin, N. (2017). How to get statistically significant effects in any ERP
  experiment (and why you shouldn't). Psychophysiology, 54(1), 146–157.
  [doi:10.1111/psyp.12639](https://doi.org/10.1111/psyp.12639)
  [Full text](https://escholarship.org/content/qt51h5x2w4/qt51h5x2w4.pdf)
- Pernet, C. R., Appelhoff, S., Gorgolewski, K. J., Flandin, G., Phillips, C., Delorme, A., &
  Oostenveld, R. (2019). EEG-BIDS, an extension to the brain imaging data structure for
  electroencephalography. Scientific Data, 6, 103.
  [doi:10.1038/s41597-019-0104-8](https://doi.org/10.1038/s41597-019-0104-8)
- Dunn et al. (2024). See the [eye tracking sources](eye_tracking.md#sources).
