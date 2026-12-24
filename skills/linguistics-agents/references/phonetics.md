# Phonetic measurements

For a confirmatory study, specify the acoustic measures, extraction settings and inclusion
criteria before collecting data (Roettger, 2019, §5.3).
See [TextGrids](textgrids.md), [forced alignment](forced_alignment.md), [pitch](pitch.md)
and [vowel formants](vowels.md).

## From recording to table

- A contrast can have several acoustic cues (Roettger, 2019, §3.1). For English stop voicing,
  examples include voice onset time and pitch at the start of the following vowel
  (Roettger, 2019, §3.1).
- Define the interval and how to measure it (Roettger, 2019, §§3.2 and 5.3). For word stress,
  the mean pitch of the rhyme and the midpoint pitch of the vowel differ in both domain
  and summary (Roettger, 2019, §3.2).
- For a trajectory, specify whether to compare landmarks or [whole curves](gamms.md)
  and how much smoothing to apply (Roettger, 2019, §§3.2 and 5.3).
- Decide how to handle hesitations, unexpected phrase boundaries and creaky intervals that
  make pitch hard to extract (Roettger, 2019, §§3.3 and 5.3). Excluding a token, a matched pair
  or a speaker can yield different samples (Roettger, 2019, §3.3).

## Recordings

Keep the [original recordings](data.md#raw-and-derived-data) unchanged and script each processing step, such
as cutting intervals or resampling. Converting compressed audio to WAV cannot
restore what compression removed (Freeman & De Decker, 2021, §II.C.1).
For deposit formats see [language archives](archiving.md#language-archives).

### Remote recording

Freeman and De Decker (2021, §§II.A–B) recorded two speakers in a booth with a field recorder
and four identical iPads. Compared with the offline iPad, recordings on the caller’s device
in Zoom, Skype and Teams preserved the relative positions of vowels but shifted some formant
values, especially between 750 and 1,500 Hz (Freeman & De Decker, 2021, §III.A.1).
Use caution when small differences in distance or overlap between low or back vowels
determine the conclusion (Freeman & De Decker, 2021, §IV.C).

- If the effect of the app on your measure is unknown, try simultaneous calls on identical
  devices with a few speakers (Freeman & De Decker, 2021, §IV.C, point 2).
- Ask which device each speaker used (Freeman & De Decker, 2021, §IV.C, point 3).
- For a poor connection, ask the speaker to record locally in the app or on a second device
  (Freeman & De Decker, 2021, §IV.C, point 4).

### Sharing recordings

Obtain permission before sharing identifiable recordings (Roettger, 2019, §5.4, note 8).
This skill keeps them out of Git (see [personal data](personal_data.md)).

## Settings that change results

Freeman and De Decker (2021, §II.C.2) inspected the [formant tracks](vowels.md) in Praat
and adjusted the number of formants by speaker and sometimes by vowel.
For pitch tracking, the floor can affect which parts of a contour the tracker follows
([Vogel et al., 2009, Discussion](pitch.md#sources)). Check flagged jumps against the recording and
spectrogram ([Steffman & Cole, 2022, §2.2](pitch.md#sources)). For comparisons between speakers see
[vowel normalisation](vowels.md#vowel-normalisation).

## Measures and degrees of freedom

If you measured several possible cues to prominence, report them all (Roettger, 2019, §5.4).
If the protocol changes after recording starts, give the reason and the number of observations
already collected (Roettger, 2019, §5.3). See [analysis choices](analysis_choices.md#multiple-tests)
for a simulation with three acoustic measures.

## Range and distribution of a measure

Plot the variables of interest and their relationships before fitting a model
(Vasishth et al., 2018, §3.1.6). For example, Vasishth et al. (2018, Figure 2)
plotted voice onset time (VOT) by speaker and stop type in each language.

VOT is negative when voicing starts before release. In the English data, 13 speakers
voiced some stops before release, so the authors could not take logs of all VOTs
across both stop types (Vasishth et al., 2018, §3.1). For example, the real
logarithm of −30 ms is undefined. Removing that observation from −30, 10 and 50 ms
changes the mean from 10 to 30 ms.

## Speaker means

When both variables are estimated speaker means, a [Bayesian](bayesian.md) measurement error model
can account for uncertainty in both using their standard errors (Vasishth et al., 2018, §3.2).
To avoid using the same trials twice, Vasishth et al. (2018, §3.2 and Figure 8) predicted
mean VOT for English voiceless stops from mean vowel duration after voiced stops.
For several productions of the same word by one speaker see
[exact repetitions](related_observations.md#exact-repetitions).

## Sources

- Vasishth, S., Nicenboim, B., Beckman, M. E., Li, F., & Kong, E. J. (2018). Bayesian data analysis in the phonetic
  sciences: A tutorial introduction. Journal of Phonetics, 71, 147–161.
  [doi:10.1016/j.wocn.2018.07.008](https://doi.org/10.1016/j.wocn.2018.07.008)
- Roettger, T. B. (2019). Researcher degrees of freedom in phonetic research. Laboratory Phonology, 10(1), 1.
  <https://doi.org/10.5334/labphon.147>
- Freeman, V., & De Decker, P. (2021). Remote sociophonetic data collection: Vowels and nasalization over video
  conferencing apps. The Journal of the Acoustical Society of America, 149(2), 1211–1223.
  [doi:10.1121/10.0003529](https://doi.org/10.1121/10.0003529).
