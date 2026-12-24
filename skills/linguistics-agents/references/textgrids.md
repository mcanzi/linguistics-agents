# TextGrids

A TextGrid is Praat's annotation file for a recording. It holds tiers of labelled intervals or points.

For ELAN, CHAT and FLEx files see [transcripts](transcripts.md#file-formats). For segments placed by a program see
[forced alignment](forced_alignment.md).

## Praat and TextGrids

Praat can save a TextGrid as text or as a binary file (Praat manual, TextGrid file formats, §9).
The long text format includes labels such as `xmin =`, the short one has one value per line
(Praat manual, §§1–3). In both, a point tier is called `TextTier` (§§1–3).

- Adjacent intervals on a tier share an endpoint and each has positive duration (Praat manual, §6).
  After combining grids, a tier can cover less than the whole recording (§6).
- Write text files in UTF-8 or UTF-16 (Praat manual, §7). For old backslash codes, use Praat’s
  “Convert to Unicode” and save a new file (§8).
- In R, `readtextgrid::read_textgrid()` reads a TextGrid into a data frame with one row per interval or point. For UTF-8
  files give the encoding (`encoding = "UTF-8"`) so that it is not guessed file by file.
- In Python, Parselmouth runs the version of Praat it contains, given by `parselmouth.PRAAT_VERSION`. That version
  can be older than the desktop program and lack [recent methods](pitch.md#methods-in-praat).
- Praat scripts run from the command line with `praat --run script.praat`, so the analysis can call them in order.
  On a Mac the program is `/Applications/Praat.app/Contents/MacOS/Praat`.

## Alignment history

Keep the original output as an intermediate result
([Sandve et al., 2013, rule 5](reproducibility.md#sources)).
Record software versions ([Sandve et al., 2013, rule 3](reproducibility.md#sources)). Record how
to reproduce each step from its inputs ([Sandve et al., 2013, rule 1](reproducibility.md#sources)).
For an alignment the inputs include the recording, transcript, acoustic model and dictionary
([Williams et al., 2024, §2.1](forced_alignment.md#sources)).

Document manual changes ([Sandve et al., 2013, rule 2](reproducibility.md#sources)).
For example, Williams et al. ([2024, §3.3](forced_alignment.md#sources)) duplicated the phone tier,
corrected the copy and recorded their decisions. See [comparing boundaries](forced_alignment.md#validating-boundaries).

## Sources

- [Williams et al. (2024)](forced_alignment.md#sources) on keeping the original and corrected alignments.
- [Sandve et al. (2013)](reproducibility.md#sources) on manual steps and intermediate results.

## Technical references

- Boersma, P. TextGrid file formats. Praat manual. <https://www.fon.hum.uva.nl/praat/manual/TextGrid_file_formats.html>
- Jadoul, Y., Thompson, B., & de Boer, B. Parselmouth documentation. <https://parselmouth.readthedocs.io/en/stable/>
- Mahr, T. readtextgrid. <https://rdrr.io/cran/readtextgrid/man/read_textgrid.html>
- Boersma, P. Calling from the command line. Praat manual.
  <https://www.fon.hum.uva.nl/praat/manual/Scripting_6_9__Calling_from_the_command_line.html>
