# Eye tracking

Use Dunn et al. (2024, table 1) to check a recording protocol or manuscript. Their consensus
checklist covers gaze and eye movements. Use the [pupillometry guide](pupillometry.md) for pupil size.

## Recording and validation

- Identify the tracker, technology, firmware, recording and presentation software and versions.
  Describe head support, lighting, eyes recorded and signals exported. For screen coordinates give
  display dimensions, resolution, viewing distance, units, origin and axis directions (A1 to A8, C1).
- Relate the native sampling frequency to the outcome. Estimating peak saccade velocity places
  different demands on sampling from estimating fixation duration. Report irregular sampling
  and any subsequent resampling separately (A4).
- Describe calibration targets, positions, timing, instructions and eye selection. Give the
  validation procedure and acceptance rule. State when drift was checked and what triggered
  recalibration. Report achieved quality alongside the criterion (A9).
- Separate accuracy from precision. Compare measured gaze with known target positions for
  systematic displacement. For scatter during steady gaze, name the statistic, such as the
  standard deviation of position or root mean square distance between consecutive samples.
  A tight group of points can still fall on the wrong word (A9 and A10).
- For a display change triggered by a saccade, measure the delay through sample acquisition,
  processing and screen refresh. For speech or [EEG](eeg.md), describe how timestamps from
  each system correspond to the same event (B1 and [timing](experiments.md#timing)).

## From samples to regions

Keep the native recording and link each derived event to its trial and sample interval. To
document the processing chain in Dunn et al. (2024, A11 and A12), answer these questions.

1. Which eye or combination of eyes entered the analysis? What happened when only one was valid?
2. Which flags identified invalid samples? Give any blink margins, rules for bridging gaps,
   filters and the order of operations. Distinguish interpolated positions from observations.
3. Which detector produced fixations and saccades? Report its version, thresholds and units,
   minimum durations and rules for merging or discarding events. Inspect examples around gaps
   and short visits to adjacent regions.
4. Save the region boundaries for each display. How were points on an edge, overlaps, moving
   targets and fixations spanning a display change assigned? Compare validation error with
   the distance between regions. If a plausible displacement changes the assignment, report
   the sensitivity of the contrast to that choice.

With a fixed rate, compare usable samples with those expected over the same recording interval.
Count samples missing at acquisition and those discarded later without counting a loss twice.
For irregular sampling report the effective frequency. Check loss over time and by participant
and condition before interpreting a difference in looking.

## Reading measures

Use the definitions in von der Malsburg and Angele (2017, p. 120). For a text read from left
to right, consider a first entry from the left. The reader fixates the target for 180 and
120 ms, returns to an earlier word for 150 ms, fixates the target for 100 ms, moves past it
and later returns for 90 ms. This constructed example tests which fixations enter each measure.

| Measure | Rule | Example |
|---|---|---|
| First fixation duration | First fixation on the target | 180 ms |
| Single fixation duration | First pass with exactly one fixation on the target | Ineligible |
| Gaze duration | Target fixations until the first exit in either direction | 300 ms |
| Go-past duration | All fixations from first entry until passing the target, including regressions | 550 ms |
| Total viewing time | Every target fixation across visits | 490 ms |

Specify reading direction and the rules for skips, first entry during a regression and trials
ending before the reader passes the region. A skipped word has no observed first fixation
duration. The authors' simulations assumed at least one fixation on the target.

## Visual world design

Ito and Knoeferle (2023, Design, visual and speech stimuli, timing, interest periods and task)
compare studies in which listeners hear speech while viewing a scene.

- Decide whether the target and competitor appear together. A visible target can attract
  most looks. Omitting it on competitor trials changes the comparison to one across trials.
  With both objects present, looking at one precludes looking at the other at that moment.
- Rotate item versions across lists and balance object positions. If competition depends on
  a picture's name, check what participants call it. Printed words constrain the name but
  also expose the spelling.
- Mark scene onset, the predictive cue and target onset for each item. Check for an existing
  looking preference before the cue. Longer preview allows inspection and can change the
  effect. Check whether the speech rate leaves time for a gaze shift before the target.
- Define the interval and justify any allowance for programming a saccade. The tutorial
  illustrates a 200 ms shift and discusses shorter estimates. Keep the actual event times.

## Visual world trial records

For a spoken instruction with a target and a competitor, apply the coordinate, processing,
loss and timing checks above (Dunn et al., 2024, A7 and A10 to B1). Record the object at
each position on each trial and the acoustic landmark used for alignment. State the time
window, bin edges and whether the observations are samples, durations or fixation onsets.

Write out the denominator. The share of valid samples on the target includes looks elsewhere
in its denominator. The share among looks to the two named objects excludes them. A bin with
only background looks gives zero for the first question and an undefined value for the second.
A bin with no valid samples answers neither. Plot coverage with the looking curves.

Distinguish whether a trial contains any target fixation from how long the listener looks
there. A brief visit and a sustained one can both count as a hit. For two objects on the
same display, Ito and Knoeferle (2023, LME) illustrate a log ratio. Name the numerator,
denominator and any constant added to handle zeros. Retain the original counts so a bin
with no looks to either object can be distinguished from an even split.

## Choosing a time course analysis

Ito and Knoeferle (2023, figure 3 and the worked analyses) compare these questions.

| Question | Analysis and checks |
|---|---|
| Is there a preference over a planned interval? | Model the trial outcome with participant and item variation. The average loses changes within the interval. |
| Does the predicted rise or fall differ between groups? | In a growth curve model, relate polynomial terms to the predicted shape. The chosen interval affects that shape. Orthogonal terms leave serial dependence to address. |
| Is there a difference somewhere in the interval? | For a cluster permutation test, shuffle exchangeable labels at the level of assignment, keeping each time series intact. Compare observed clusters with the maximum cluster statistic per permutation. Cluster edges cannot date the effect. |
| Can a prespecified curve describe each participant? | Before bootstrapping differences of time series, overlay individual fits on the observations. The authors found poor fits with few trials per condition. A smooth group average can hide this problem. |
| How do complex trajectories differ? | Plot the difference between fitted smooths with uncertainty. In the tutorial's additive mixed model, the authors checked residual autocorrelation before and after modelling it and restarted the series at each trial. |
| Does divergence occur earlier in one group? | Given evidence of an effect, define a sustained divergence and bootstrap its timing. Compare the divergence times directly. Record resamples without a qualifying run. The first divergence says little about duration. |

## Multiple measures

Specify which combinations of measure and region could support the same claim. In simulations
of four correlated durations in one region, accepting any unadjusted test at .05 gave 14.8%
false positives under the null. Bonferroni correction gave 4.2%. Requiring two significant
measures performed poorly when only one measure could carry the effect (von der Malsburg &
Angele, 2017, table 3 and figure 5).

Include the decision rule in the [power analysis](power.md). A difference in significance
between first fixation and total viewing time cannot date a cognitive process. The measures
share fixations and can differ substantially in power (figure 6).

## Sources

- Dunn, M. J., Alexander, R. G., Amiebenomo, O. M., Arblaster, G., Atan, D., Erichsen, J. T.,
  Ettinger, U., Giardini, M. E., Gilchrist, I. D., Hamilton, R., Hessels, R. S., Hodgins, S.,
  Hooge, I. T. C., Jackson, B. S., Lee, H., Macknik, S. L., Martinez-Conde, S., Mcilreavy, L.,
  Muratori, L. M., Niehorster, D. C., Nyström, M., Otero-Millan, J., Schlüssel, M. M., Self, J. E.,
  Singh, T., Smyrnis, N., & Sprenger, A. (2024). Minimal reporting guideline for research involving
  eye tracking (2023 edition). Behavior Research Methods, 56(5), 4351–4357.
  [doi:10.3758/s13428-023-02187-1](https://doi.org/10.3758/s13428-023-02187-1)
- Ito, A., & Knoeferle, P. (2023). Analysing data from the psycholinguistic visual-world
  paradigm: Comparison of different analysis methods. Behavior Research Methods, 55, 3461–3493.
  [doi:10.3758/s13428-022-01969-3](https://doi.org/10.3758/s13428-022-01969-3)
- von der Malsburg, T., & Angele, B. (2017). False positives and other statistical errors in
  standard analyses of eye movements in reading. Journal of Memory and Language, 94, 119–133.
  [doi:10.1016/j.jml.2016.10.003](https://doi.org/10.1016/j.jml.2016.10.003)
