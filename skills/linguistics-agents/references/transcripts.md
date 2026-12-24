# Transcripts and time-aligned annotation

Keep the original transcript and record how the analysis table was derived
([Wilson et al., 2017, 1a and 1e](project.md#sources)).
For long recordings, a clip can contain several vocalisations, and a transcriber may split one
or change its boundaries ([Casillas & Cristia, 2019, §5.1](annotation.md#sources)).
See [timing of turns](turn_timing.md), [gesture and sign](movement.md) and
[qualitative research](qualitative.md).

## File formats

- In [ELAN](https://www.mpi.nl/corpus/html/elan/ch02.html), a tier can refer to a parent tier.
  A symbolic subdivision orders units without timing each one. A time subdivision assigns each
  unit an interval within the parent annotation (ELAN manual, §2.1).
- A Praat [TextGrid](textgrids.md#praat-and-textgrids) holds tiers of points or intervals
  ([Praat manual, §§1–3](textgrids.md#technical-references)).
- The [CHAT manual](https://talkbank.org/0info/manuals/CHAT.html) specifies headers for languages
  and participants. Using the same transcription conventions across corpora lets one script analyse
  them together ([Casillas & Cristia, 2019, §3.2.3.1](annotation.md#sources)).
- In [FLEx](https://software.sil.org/fieldworks/features/orientation-to-fieldworks/interlinearize-texts/),
  you can split a word into morphemes and link each to a lexical entry.

## Transcription conventions

For interviews, decide how much detail to keep before transcribing, based on the research question
(McMullin, 2023, How to transcribe?). Two transcribers can hear the same passage differently
(McMullin, 2023, Epistemological and ethical considerations).

- Decide whether to retain repetitions, false starts and fillers (McMullin, 2023, Qualitative
  research and transcription). Even in a transcript edited for readability, mark laughter or a sigh
  when it affects the meaning (McMullin, 2023, How to transcribe?).
- Time stamps help locate unclear passages in the recording (McMullin, 2023, How to transcribe?).
- Give an external transcriber instructions and examples, then check passages against the audio
  (McMullin, 2023, Who transcribes?).

Of 133 interview studies in Voluntas, 41% omitted any mention of transcription and another 11%
mentioned transcripts without describing the process (McMullin, 2023, Figure 1).
Report who transcribed and what they retained (McMullin, 2023, Writing about transcription).
For outsourced work, describe how you checked accuracy and protected confidentiality
(McMullin, 2023, Writing about transcription).

## Glosses

The [Leipzig Glossing Rules](glossing.md#glossing-conventions), rule 2, require matching hyphens
in each segmented word and its gloss. For example, the following check assumes one word per row
with no missing values.

```r
hyphens <- function(x) nchar(x) - nchar(gsub("-", "", x, fixed = TRUE))
examples[hyphens(examples$segmented) != hyphens(examples$gloss), ]
```

For example, `abur-u-n` and `they-OBL` have different counts.
The [full gloss](glossing.md) is `they-OBL-GEN` (Leipzig Glossing Rules, example 2).
Equal counts cannot detect a wrong label.

For elicited data, describe the stimulus and how the example was obtained
([Berez-Kroeker et al., 2018, §2](glossing.md#sources)).
For a recording, identify the passage by its start and end times where privacy permits
([Berez-Kroeker et al., 2018, §2 and note 6](glossing.md#sources)).

## Automatic transcripts

Check automatic transcripts against the recording for omissions, speaker confusions and decisions
about punctuation, interruptions and hesitations (McMullin, 2023, Technology and transcription).
Before using a cloud service, check where recordings will be stored and whether the institution
permits that storage (McMullin, 2023, Before transcribing, ethics and data management).
See [personal data](personal_data.md) and [checking automatic counts](annotation.md#samples-from-long-recordings).

## Sources

- [Berez-Kroeker et al. (2018)](glossing.md#sources) on documenting sources.
- [Casillas & Cristia (2019)](annotation.md#sources) on long recordings.
- [Wilson et al. (2017)](project.md#sources) on keeping the original data and recording changes.
- McMullin, C. (2023). Transcription and qualitative methods: Implications for third sector research. Voluntas, 34(1),
  140–153. [doi:10.1007/s11266-021-00400-3](https://doi.org/10.1007/s11266-021-00400-3).
