# Cognitive pupillometry

Ask whether the outcome is a response to an event, a sustained state or an individual difference.
Mathôt and Vilotijević (2023) describe experiments with discrete trials. Their baseline procedure removes some
of the very variation a study of resting pupil size might seek to explain.

## Designing a listening experiment

Apply the experimental design section of Mathôt and Vilotijević (2023) to the proposed contrast.

- Draw the trial from the previous response through the next stimulus. Mark sentence onset, the critical
  word, any change on screen, the response cue and the response. Decide which event defines time zero.
  If words differ in duration, check what the listener is hearing at each end of the analysis window.
- Keep the display constant while the participant listens. A change in the fixation symbol can evoke a
  response of its own. Check sound level across conditions. If a level difference is the manipulation,
  consider how a sensory response limits an interpretation in terms of effort.
- Pilot a delayed response. A key press can elicit dilation. If listeners respond sooner on easy trials,
  their pupils may dilate sooner even when difficult sentences require more effort.
- For an isolated event the authors suggest allowing 2 to 3 seconds without another event and at least
  3 seconds between trials. Check the return towards baseline in the pilot. With continuous speech,
  several words can contribute to one response. A peak after a word cannot identify its cause.

## Recording conditions

Measure illuminance in lux at the participant's head facing the screen and display luminance in cd/m².
Record the background and stimulus values separately. Avoid glare and check whether pupils have room
to dilate and constrict. With different pictures, consider local luminance where people look, contrast,
colour and movement even when mean luminance matches (Mathôt & Vilotijević, 2023, Experimental design).

Check [gaze quality](eye_tracking.md) and log trial identifiers and event times with the pupil samples.
Record the eye, sampling rate, pupil measure and units. A camera can record a smaller apparent pupil
when the eye turns away. Plot horizontal and vertical gaze by condition, especially during reading.
A correction for camera angle cannot remove the physiological response to an eye movement.

## From samples to trials

Follow the sequence in Mathôt and Vilotijević (2023, Preprocessing, figures 4 to 9). Preserve the source
samples and identify which values were measured, removed or reconstructed.

1. Decode the tracker's missing value codes. Inspect the rapid fall and recovery around a blink.
   The eyelid can obscure part of the pupil while the tracker still returns a number.
2. Mark invalid samples on both sides of each gap. State how the detector identifies the start and end,
   how much time it adds and the longest gap it will bridge. Check these settings on the actual device.
3. For a short gap with valid neighbours, linear interpolation joins the two endpoints. The tutorial's
   cubic spline uses two further samples, one on either side. Inspect the fit over successive blinks.
   Leave gaps without adequate support missing. Keep a count of the original losses.
4. Detect blinks at the original rate before reducing the sampling rate. Report any smoothing or filtering
   and the resulting time resolution. Check that the retained samples resolve the planned measure,
   particularly if estimating velocity.
5. Keep arbitrary units unless the conversion to diameter is known for this setup. If using artificial
   pupils of known size, report the fitted conversion and apply it before computing changes.

## Baseline and exclusions

Choose a period unaffected by the manipulation. In a sentence, context before the critical word may
already differ between conditions. Plot the uncorrected traces through that period. Ask what part of
the contrast would disappear if each trial started at zero.

For evoked change, Mathôt and Vilotijević (2023, Baseline correction) favour subtracting the trial's
baseline mean. Division by an unusually small baseline can magnify an artefact. Even subtraction can
turn a partial blink at baseline into an apparent sustained dilation. Flag trials with no usable baseline.
A negative association between baseline and subsequent change can arise from regression to the mean.

Inspect overlaid trial traces and baseline histograms for each participant with conditions combined.
Look for downward spikes and abrupt rises immediately after correction. Then compare blinks, gaze and
usable coverage across conditions. Interpolation fills a gap but leaves any later constriction due to
the blink. Report the exclusion rule, counts by reason and whether behavioural data remain usable.

### Diagnosing an early difference

Mathôt et al. (2018, figures 1 to 5) simulated 200 trials. Two blinks during baseline in
one condition reversed the apparent direction of the difference after division. In their
recorded data a few very small baselines produced an abrupt rise after correction.

If the curves diverge within about 220 ms of the proposed cause, check the timing of earlier
events and compare raw and corrected curves for the same trials. Plot baseline frequencies
on a logarithmic count axis to reveal rare values. Trace the low tail back to individual
recordings even when the detector found no blink. Justify a lower limit from the recordings
and show how excluding those trials affects the contrast. The authors' threshold of 400
was specific to their data and tracker units.

## Testing the prediction

Mathôt and Vilotijević (2023, Visualization and statistical analysis) distinguish several questions.

- For a predicted interval, define the trial mean and minimum coverage before inspecting the contrast.
  Plot the entire response with event markers alongside the [model estimate](statistics.md).
- To search an interval, specify how the analysis handles repeated tests. A run of adjacent small
  p values has no calibrated error rate on its own. For a cluster test describe the permitted
  permutations, cluster statistic and search interval.
- If the data determine where to measure, separate selection from testing. In the tutorial's
  cross-validation example, the authors select a time point on training trials and test it on
  separate trials. Different folds can select different times. Averaging the selected times
  does not estimate response onset.

Report the units, direction of subtraction, uncertainty and number of trials contributing over time.
Discuss any remaining differences in visual input, gaze, blink rate or response timing before
attributing dilation to listening effort.

## Sources

- Mathôt, S., Fabius, J., Van Heusden, E., & Van der Stigchel, S. (2018). Safe and sensible
  preprocessing and baseline correction of pupil-size data. Behavior Research Methods, 50(1), 94–106.
  [doi:10.3758/s13428-017-1007-2](https://doi.org/10.3758/s13428-017-1007-2)
- Mathôt, S., & Vilotijević, A. (2023). Methods in cognitive pupillometry: Design, preprocessing, and
  statistical analysis. Behavior Research Methods, 55(6), 3055–3077.
  [doi:10.3758/s13428-022-01957-7](https://doi.org/10.3758/s13428-022-01957-7)
