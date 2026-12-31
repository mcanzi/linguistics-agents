# Forced alignment

Forced alignment uses a transcript to locate words and phones in a recording (MacKenzie & Turton,
2020, §2.1). For the Montreal Forced Aligner (MFA), see [aligning recordings](#aligning-recordings)
and [TextGrids](textgrids.md).

## Choosing a model

- Use a transcript of what the speaker said, including repetitions and false starts
  (Williams et al., 2024, §5.2.4).
- Match the pronunciation dictionary to the phones in the acoustic model (Williams et al., 2024, §2.1).
  If a substitution consistently causes errors, add pronunciation variants to the dictionary
  (Williams et al., 2024, §5.2.2).
- An American English model may assign the same vowel label to two distinct vowels in a British
  variety (MacKenzie & Turton, 2020, §6).
- If [boundary errors](#validating-boundaries) persist after correcting the transcript and dictionary,
  consider adapting the acoustic model or training one on the recordings (Williams et al., 2024, §5.2.4).

## Installing the aligner

In this example the researcher installs MFA and its American English models locally, following the
[installation instructions](https://montreal-forced-aligner.readthedocs.io/en/latest/installation.html)
and the [MFA first steps](#technical-references).

```sh
conda create -n aligner -c conda-forge montreal-forced-aligner -y
conda activate aligner
mfa model download acoustic english_us_arpa
mfa model download dictionary english_us_arpa
```

## Aligning recordings

Pair the sound and transcript files by name, apart from the extension (MFA, First steps).
Check the speaker, file and utterance counts and the words missing from the dictionary in the validator
output (MFA, First steps). Inspect a sample of generated pronunciations before adding them to the
dictionary (MFA, First steps, Generating a pronunciation dictionary).

```sh
mfa validate data/raw/corpus english_us_arpa english_us_arpa
mfa align data/raw/corpus english_us_arpa english_us_arpa data/aligned
```

MFA writes the aligned [TextGrids](textgrids.md) to `data/aligned` (MFA, First steps).
The command `mfa model inspect acoustic english_us_arpa` displays the model details (MFA, First steps).

### Project rules for recordings

For [personal data](personal_data.md), the researcher reviews the script and runs it privately unless
they have approved local analysis for that session.
Keep identifying paths and output out of the agent session and exclude the output folder from Git.
Before using [WebMAUS](https://clarin.phonetik.uni-muenchen.de/BASWebServices/interface/WebMAUSBasic),
check the terms and whether consent covers sending recordings to the service.

## Validating boundaries

For duration or voice onset time, correct boundaries by hand (Williams et al., 2024, §5.2.4).
An early boundary after a pause may capture the whole sound and enough silence to shift even a
midpoint measurement (Williams et al., 2024, §4.4.4).

1. MacKenzie and Turton (2020, §3.3) checked about 300 words from each recording in Praat.
   Williams et al. (2024, §3.3) corrected a [copy of the phone tier](textgrids.md#alignment-history)
   by listening to transitions and inspecting the waveform and spectrogram.
2. Compare the absolute timing differences and the percentage within a stated tolerance
   (Williams et al., 2024, §§3.4.1 and 3.4.3). Compare these with differences between people on the
   same material where available (MacKenzie & Turton, 2020, §2.3).
3. For whole segments, divide the duration shared by both intervals by the duration of their union
   (Williams et al., 2024, §3.4.2).
4. Inspect unusually long segments for untranscribed words or repetitions (Williams et al., 2024, §5.2.1).
   Duration alone can miss inserted sounds (Williams et al., 2024, §5.2.3).

## Worked example

MacKenzie and Turton (2020, §§3.2–3.3) compared two aligners with hand corrections for six British
varieties, one speaker each. For one speaker reading aloud, DARLA’s mean onset displacement was 6.4 ms
and 90% of onsets fell within 20 ms of the correction (MacKenzie & Turton, 2020, Table 5).
For spontaneous speech from the same speaker, the figures were 12.9 ms and 87% (Table 5).
The recordings were six years apart (Table 2).

## Sources

- MacKenzie, L., & Turton, D. (2020). Assessing the accuracy of existing forced alignment software on varieties of
  British English. Linguistics Vanguard, 6(s1), 20180061.
  [doi:10.1515/lingvan-2018-0061](https://doi.org/10.1515/lingvan-2018-0061). Read as the [author
  manuscript](https://eprints.lancs.ac.uk/id/eprint/139103/1/Forced_alignment_paper_Vanguard.pdf).
- Williams, S., Foulkes, P., & Hughes, V. (2024). Analysis of forced aligner performance on L2 English
  speech. Speech Communication, 158, 103042.
  [doi:10.1016/j.specom.2024.103042](https://doi.org/10.1016/j.specom.2024.103042).

## Technical references

- McAuliffe, M., et al. Montreal Forced Aligner: first steps.
  <https://montreal-forced-aligner.readthedocs.io/en/latest/first_steps/index.html>
