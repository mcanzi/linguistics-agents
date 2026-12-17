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

## Settings that change results

The formant ceiling, the number of formants, the window length, the pitch range and the time step all change the
measurements. Each setting is written in the script, chosen for the speakers (a formant ceiling suited to their
vocal tract length, a pitch range suited to their voices), and recorded in `decisions.md`. Check a sample of formant
and pitch tracks by eye for every speaker, and report how many measurements were corrected or excluded.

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

Trajectories of formants or f0 can be analysed whole with generalised additive mixed models (`mgcv`), with the same
care about random effects as in [statistics.md](statistics.md).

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

- Boersma, P. TextGrid file formats. Praat manual. <https://www.fon.hum.uva.nl/praat/manual/TextGrid_file_formats.html>
- Flynn, N., & Foulkes, P. (2011). Comparing vowel formant normalization methods. In *Proceedings of the 17th
  International Congress of Phonetic Sciences* (pp. 683–686). Hong Kong.
- McAuliffe, M., et al. Montreal Forced Aligner: first steps.
  <https://montreal-forced-aligner.readthedocs.io/en/latest/first_steps/index.html>
- Jadoul, Y., Thompson, B., & de Boer, B. Parselmouth documentation. <https://parselmouth.readthedocs.io/en/stable/>
- Mahr, T. readtextgrid. <https://github.com/tjmahr/readtextgrid>
- PARADISEC. File formats. <https://www.paradisec.org.au/deposit/file-formats/>
- Roettger, T. B. (2019). Researcher degrees of freedom in phonetic research. *Laboratory Phonology*, 10(1), 1.
  <https://doi.org/10.5334/labphon.147>
