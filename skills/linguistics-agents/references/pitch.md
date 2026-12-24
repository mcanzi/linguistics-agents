# Pitch contours

A pitch contour traces the fundamental frequency (f0) of the voice over time. The mean describes the level
and the standard deviation describes the spread. Two contours with the same values in reverse order have
identical means and standard deviations.

## Pitch range of the tracker

The pitch floor sets the lowest frequency the tracker will consider. In Praat, a high floor can exclude low
frequencies and a low floor can make it harder to follow rapid changes (Vogel et al., 2009, Discussion).

Vogel et al. (2009, Method) compared 13 preset ranges with individual hand scoring of telephone recordings
from 20 speakers. Some presets gave comparable results for typical voices, but the authors caution against
applying them to atypical voices (Vogel et al., 2009, Discussion).

For the women reading a passage, changing only the ceiling changed the mean of the individual f0 standard
deviations (Vogel et al., 2009, Table 2C).

| Pitch range | Mean standard deviation |
|---|---:|
| 100 to 300 Hz | 22.31 Hz |
| 100 to 600 Hz | 39.96 Hz |

See also [formant settings](phonetics.md#settings-that-change-results).

### Methods in Praat

Since 2023 the [Praat manual](https://www.fon.hum.uva.nl/praat/manual/how_to_choose_a_pitch_analysis_method.html)
has recommended filtered autocorrelation for intonation and raw cross-correlation for voice analysis.

| Command in Praat 6.4 | Standard range |
|---|---|
| `To Pitch (filtered autocorrelation)...` | 50 to 800 Hz |
| `To Pitch (raw autocorrelation)...` | 75 to 600 Hz |
| `To Pitch...`, in older scripts | 75 to 600 Hz with raw autocorrelation |

- The filter weakens candidates in the upper half of the range, so set the top of a filtered analysis
  [much higher](https://www.fon.hum.uva.nl/praat/manual/pitch_analysis_by_filtered_autocorrelation.html)
  than the ceiling of a raw one.
- For voicing during the closure of [b] or [d], the manual suggests lowering the silence threshold from 0.09
  to about 0.01.
- [Parselmouth](https://parselmouth.readthedocs.io/en/stable/) 0.4.7 contains Praat 6.1.38, which lacks the
  filtered methods.

## Inspecting pitch tracks

- To flag abrupt changes between adjacent f0 samples, set a threshold based on the speed of a rise or
  fall and the time between samples (Steffman & Cole, 2022, §§1.2–1.3).
- Listen to the recording and compare the contour with the spectrogram (Steffman & Cole, 2022, §2.2).
  At the strictest setting, 51 of
  507 flagged files contained genuine fast changes (Steffman & Cole, 2022, §2.2, Figure 1).
- A check restricted to octave jumps detected only 15% of the files with errors identified by hand in that
  study (Steffman & Cole, 2022, §3.1). Tracking errors without jumps can escape a check based on differences
  between samples (Steffman & Cole, 2022, §1).

## Comparing contours

The interval in semitones between two frequencies is 12 × log2(f / reference). A rise from 100 to 150 Hz and one
from 200 to 300 Hz both span about 7 semitones, although the second is twice as large in Hz.

For a rise followed by a fall, the question may concern how f0 changes over time. A smooth can describe a
nonlinear trajectory without specifying a polynomial degree in advance
([Coretta & Casillas, 2025, §§1–1.1](gamms.md#sources)). See [curves that vary by speaker](varying_curves.md).

## Sources

- Vogel, A. P., Maruff, P., Snyder, P. J., & Mundt, J. C. (2009). Standardization of pitch-range settings in
  voice acoustic analysis. Behavior Research Methods, 41(2), 318–324.
  [doi:10.3758/BRM.41.2.318](https://doi.org/10.3758/BRM.41.2.318)
- Steffman, J., & Cole, J. (2022). An automated method for detecting F0 measurement jumps based on sample-to-sample
  differences. JASA Express Letters, 2(11), 115201.
  [doi:10.1121/10.0015045](https://doi.org/10.1121/10.0015045).
