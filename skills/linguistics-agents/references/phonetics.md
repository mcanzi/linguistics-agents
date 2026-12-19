# Phonetics and speech

## Recordings

- Record and keep audio in a lossless format, WAV or FLAC. MP3 and other lossy formats change the spectrum and are
  not used for acoustic measures. For archiving, PARADISEC asks for WAV as close to 24 bit and 96 kHz as possible.
- Keep the original recordings unchanged in `data/raw/`. Use code to cut, resample or filter copies. Document
  each operation in the code and save the copies in a separate folder outside Git.
- Recordings identify their speakers and are personal data ([privacy.md](privacy.md)). They stay out of Git and go
  to an archive with access conditions, as the consent form allows.

## Praat and TextGrids

TextGrids are text files. Praat reads them in a long format, with labels such as `xmin =`, and a short format with
one value per line. Interval tiers cover the whole file without gaps or overlaps. Point tiers are called `TextTier`
in the file. Write TextGrids in UTF-8, never Latin-1 or MacRoman, and convert old ones with Praat's
"Convert to Unicode" when they hold backslash codes such as `\ct` for ɔ.

- In R, `readtextgrid::read_textgrid()` reads a TextGrid into a data frame with one row per interval or point. Give the
  encoding (`encoding = "UTF-8"`) so that it is not guessed file by file.
- In Python, Parselmouth runs Praat with the same algorithms and output. `parselmouth.PRAAT_VERSION`
  gives the Praat version it contains.
- Praat scripts run from the command line with `praat --run script.praat`, so the analysis can call them in order.

## Alignment history

Give each recording, tier and interval a stable reference. Preserve the original TextGrid, aligner version,
language model, pronunciation dictionary, transcript checksum and alignment settings. Save an edited TextGrid
separately. Record each boundary correction with the old and new times, editor, reason and affected intervals.
After splits or merges retain a mapping to the old intervals. Check tier coverage and ordering again.

Record the annotation version used for each measurement. Recompute affected measurements after correction.
Review a sample by speaker and condition, including rejected tokens. Save the rejection reasons and compare
automatic and corrected values before deciding which to analyse.

## Validating boundaries

McAuliffe et al. (2026, sections 4 to 6) compared aligners against manually corrected
recordings. Their results differed across read and spontaneous speech. Test the intended
population and speech style before relying on a benchmark.

- Evaluate word and phone boundaries separately. If adjacent intervals leave a gap, decide
  whether the comparison uses the preceding offset or following onset.
- Match phone sequences before computing timing errors. Record how labels map between phone
  inventories. A nearby boundary can separate the wrong phones. Count unmatched boundaries
  and label mismatches alongside the timing errors on matched pairs.
- Report mean absolute error and the proportion within a tolerance justified by the measure.
  If estimating a short vowel's duration, inspect both boundaries and the resulting duration.
- Check dictionary coverage and variants, including reductions and homographs. The authors
  found more benefit from adaptation when transferring a model across languages than for
  varieties common in the training data. Compare candidate models on the same reference intervals.

## Settings that change results

The formant ceiling, the number of formants, the window length, the pitch range and the time step all change the
measurements. Each setting is written in the script, chosen for the speakers (a formant ceiling suited to their
vocal tract length, a pitch range suited to their voices), and recorded in `decisions.md`. Check a sample of formant
and pitch tracks by eye for every speaker, and report how many measurements were corrected or excluded.

## Inspecting pitch tracks

Sostarics and Cole (2024, figures 1 and 4 to 8) compared original contours, exclusion of
flagged files and correction of individual samples. Their demonstration used rising contours
from four speakers. Use it to plan an inspection, without assuming the same recovery rate.

1. Plot the contour against the spectrogram and listen to the corresponding passage. Check abrupt jumps near
   consonants, glottalisation and external noise. Apparent pitch halving can reflect real
   period doubling. Ask whether voice quality is part of the phenomenon being studied.
2. Keep the original value, a retention flag, any correction factor and the reason. Correct
   a clear octave error only after checking the signal. Review disputed passages separately.
3. Overlay the original and revised tracks. Inspect changes per unit of elapsed time across
   gaps. Removing samples near a turn can erase the curvature that distinguishes two tunes.
   Compare the fitted contrast with and without disputed corrections.

## Forced alignment

The Montreal Forced Aligner runs on the researcher's computer. In this example the researcher aligns the
recordings locally with the English models.

```sh
mfa validate data/raw/corpus english_us_arpa english_us_arpa
mfa align data/raw/corpus english_us_arpa english_us_arpa data/aligned
```

Pair each sound file with a transcript of the same base name in the corpus folder. The aligner produces TextGrids.
For personal data, have the researcher review and run the alignment script locally. Keep identifying file names
and command output out of the agent session. List the output folder in `.gitignore` when the
transcripts hold personal data. Model names and model versions change between releases, so record the MFA version
and the models (`mfa model inspect acoustic english_us_arpa`), and pin the version for the whole project.
Pronunciations from grapheme-to-phoneme models are spot-checked by a person before alignment, as the MFA
documentation advises. Check a sample of alignments by eye and report how many were corrected.

WebMAUS, from the Bavarian Archive for Speech Signals, aligns on a server in Munich. The recordings then leave the
computer, so check its terms of use and the consent form first.

### Installing the aligner

Before the first alignment, the researcher installs the aligner and downloads the English models.
`conda list montreal-forced-aligner` then shows the installed version.

```sh
conda create -n aligner -c conda-forge montreal-forced-aligner -y
conda activate aligner
mfa model download acoustic english_us_arpa
mfa model download dictionary english_us_arpa
```

## Measures and degrees of freedom

Roettger (2019) describes the choices involved in measuring speech. Choose the acoustic parameter (duration, intensity,
f0, formants or spectral tilt) and the domain (segment, syllable or rhyme). Decide whether to use the mean, minimum,
maximum, midpoint value or slope. Specify exclusions for hesitations, creaky voice, unexpected phrasing or accents.
Record the covariates and any normalisation or smoothing. Each can change the result, and trying several inflates false
positives ([statistics.md](statistics.md)). Fix them before the analysis, in a preregistration or in `decisions.md`, and
report the alternatives that were tried.

## Voice onset time

Plot the signed measurements by stop category and speaker before choosing a transformation.
Prevoicing can give negative values. A log transform of positive values alone can change which
categories and speakers contribute. Vasishth et al. (2018, section 3.1, [sources](statistics.md#sources))
restricted their analysis to stops with a long lag and left the comparison across stop types open.

When using a speaker mean as a predictor, identify the tokens used to estimate it. In sections
3.2 and 3.3 the authors estimated typical vowel duration from another set of stops and carried
the standard errors of both speaker means into a measurement error model. Report the number
of observations behind each mean and ask how accurately the proxy measures speaking rate.

## Comparing contours

Dian et al. (2026, sections 2 and 4) compared two analyses of continuation rises. For overall
shape, Legendre coefficients can summarise slope and curvature. Specify the polynomial degree,
which coefficients enter the tests and how the analysis handles repeated tokens per speaker.
Check the fit at the edges.

For a local difference, a generalised additive mixed model can estimate smooth trajectories by
condition. Specify the overall level terms, smooths and variation across speakers and tokens.
Plot the predicted difference with uncertainty against the observed data. A curve through a
voiceless gap is an estimate. Show where observations support it and check residual dependence
within each token.

State the endpoints used to normalise time and retain the segment boundaries. The same fraction
of a phrase can fall on different syllables. To compare alignment, relate the fitted curves to
those landmarks. Record how tokens were classified before fitting. The authors used different
pitch extraction procedures for their two analyses, so the comparison also includes that choice.

## Vowel normalisation

Choose a method according to which speaker differences the study aims to preserve. Flynn and Foulkes
(2011) compared 20 methods on 20 Nottingham speakers. All reduced variation in vowel space area
relative to raw Hz on their measure. The ranking depended on whether they measured area or overlap.

Lobanov normalisation standardises each formant separately within each speaker. In this example,
missing F1 values stay missing. A speaker with fewer than two observations or no variation has no
defined z-scores. Check these speakers and their vowel coverage before analysis.

```r
tokens <- tokens |>
  dplyr::mutate(f1_lobanov = {
    spread <- sd(f1_hz, na.rm = TRUE)
    if (is.na(spread) || spread == 0) NA_real_ else (f1_hz - mean(f1_hz, na.rm = TRUE)) / spread
  }, .by = speaker)
```

## Sources

- Flynn, N., & Foulkes, P. (2011). Comparing vowel formant normalization methods. In *Proceedings of the 17th
  International Congress of Phonetic Sciences* (pp. 683–686). Hong Kong.
- Roettger, T. B. (2019). Researcher degrees of freedom in phonetic research. Laboratory Phonology, 10(1), 1.
  <https://doi.org/10.5334/labphon.147>
- McAuliffe, M., Gunter, K., Wagner, M., & Sonderegger, M. (2026). Montreal Forced Aligner and
  the state of speech-to-text alignment in 2026. Interspeech 2026, 347–356.
  [doi:10.21437/Interspeech.2026-2734](https://doi.org/10.21437/Interspeech.2026-2734)
- Sostarics, T., & Cole, J. (2024). PitchMendR: A tool for the diagnosis and treatment of F0
  irregularities. Speech Prosody 2024, 289–293.
  [doi:10.21437/SpeechProsody.2024-59](https://doi.org/10.21437/SpeechProsody.2024-59)
- Dian, A., Baltazani, M., Armostis, S., & Payne, E. (2026). Reconciling dynamic data analysis
  with linguistic reality: Comparing Legendre polynomial modelling and GAMM applied to prosodic
  contact. Interspeech 2026, 560–564.
  [doi:10.21437/Interspeech.2026-2585](https://doi.org/10.21437/Interspeech.2026-2585)

## Technical references

- Boersma, P. TextGrid file formats. Praat manual. <https://www.fon.hum.uva.nl/praat/manual/TextGrid_file_formats.html>
- McAuliffe, M., et al. Montreal Forced Aligner: first steps.
  <https://montreal-forced-aligner.readthedocs.io/en/latest/first_steps/index.html>
- Jadoul, Y., Thompson, B., & de Boer, B. Parselmouth documentation. <https://parselmouth.readthedocs.io/en/stable/>
- Mahr, T. readtextgrid. <https://github.com/tjmahr/readtextgrid>
- PARADISEC. File formats. <https://www.paradisec.org.au/deposit/file-formats/>
