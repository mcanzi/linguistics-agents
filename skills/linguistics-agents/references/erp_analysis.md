# ERP analysis

See [EEG processing](eeg.md#processing-and-artefacts) and [other EEG analyses](eeg_continuous.md).

## Amplitude, latency and inference

Mean amplitude is the average voltage over a chosen interval. Noise can bias the peak away from zero
(Kappenman et al., 2021, section 3.2). Kappenman et al. (2021, section 2.6.5) applied a 20 Hz low pass filter
before measuring peaks to reduce the influence of high frequency noise.

Peak latency gives the time of the extreme voltage. On a difference wave, the 50% area latency divides the area
within the interval in half (Kappenman et al., 2021, section 2.6.5). To estimate onset, Kappenman et al. (2021,
section 2.6.5) moved the measurement window 100 ms earlier and found when the wave reached half its peak
amplitude on the way to the peak.

### The N400 relatedness effect

Kappenman et al. (2021, figure 2 and tables 1 and 2) subtracted the response to related words from the response
to unrelated words at CPz and measured N400 amplitude and midpoint latency from 300 to 500 ms.
Across participants, mean amplitude averaged
−7.61 µV and peak amplitude averaged −11.04 µV (Kappenman et al., 2021, table 3). The average peak latency was
370 ms and the average 50% area latency was 388 ms (Kappenman et al., 2021, table 3).

## Choosing electrodes and time windows

For a planned test, choose sites and windows so that selection and the test statistic are independent under the
null hypothesis (Kriegeskorte et al., 2009, figure 4). Luck and Gaspelin (2017, pp. 147–149) randomly split
trials from one condition, inspected the grand averages and chose sites and intervals where the sets appeared
to differ. The P1 interaction between trial type and hemisphere and the P2 main effect of trial type were
significant after this visual search (Luck & Gaspelin, 2017, pp. 147–149).

- Specify the sites and interval from earlier work where possible, allowing for differences in stimulus properties
  that could change the timing (Luck & Gaspelin, 2017, p. 149).
- A separate localiser task can identify sites and timing for each participant if the response has a similar
  distribution and latency in both tasks (Luck & Gaspelin, 2017, p. 149).
- A collapsed localiser uses the waveform averaged across conditions to choose sites and times
  (Luck & Gaspelin, 2017, p. 150).
- For a search across sites and times, correct for the multiple tests (Luck & Gaspelin, 2017, p. 150).

Kappenman et al. (2021, section 2.6.2) summed consecutive significant t statistics at a selected site and compared
cluster masses with a permutation distribution. A significant cluster leaves the exact onset uncertain because
the test controls errors at the cluster level (Kappenman et al., 2021, section 2.6.2). Testing the same difference
again within the selected window reuses the evidence (Kappenman et al., 2021, section 2.6.2).

## Counting tests

An ANOVA with four factors yields 2⁴ − 1 = 15 main effects and interactions. Luck and Gaspelin (2017, table 2)
simulated 10,000 experiments with all effects absent. At a threshold of .05, the average rejection rate per test
was 5%, and 5,325 experiments had at least one significant test (Luck & Gaspelin, 2017, table 2).

If the hypothesis concerns amplitude across a region, consider averaging over its electrodes to reduce the number
of tests (Luck & Gaspelin, 2017, pp. 154–155). With identical samples and weights, averaging voltages over sites
and then over time gives the same mean as reversing the order. The mean of the peaks can differ from the peak of
the mean waveform (Luck & Gaspelin, 2017, footnote 3).

## Sources

- [Kappenman et al. (2021)](eeg.md#sources)
- Luck, S. J., & Gaspelin, N. (2017). How to get statistically significant effects in any ERP experiment (and why you
  shouldn't). Psychophysiology, 54(1), 146–157. [doi:10.1111/psyp.12639](https://doi.org/10.1111/psyp.12639)
- [Kriegeskorte et al. (2009)](prediction.md#sources) on choosing sites and times from the data that are tested.
