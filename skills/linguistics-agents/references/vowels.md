# Vowel formants

Here a formant is a resonance of the vocal tract (Kent & Vorperian, 2018, §1.3). A spectral peak
can reflect two close resonances (Kent & Vorperian, 2018, §1.3). For a confirmatory study, specify the measures and
[settings](phonetics.md#settings-that-change-results) before collecting data
([Roettger, 2019, §5.3](phonetics.md#sources)).

## Measuring formants

The midpoint of a vowel can fall where the second formant (F2) is still changing, as it does for
/u/ in Kent and Vorperian (2018, Figure 1). For a single measurement, specify how to choose the
time point if the formants never settle (Kent & Vorperian, 2018, §§5 and 11).
For changes over time, see [landmarks and curves](gamms.md).

- Choose the frequency range to cover the formants of interest for the speakers studied
  (Kent & Vorperian, 2018, §6.4). Published ranges for the same age and sex can flag estimates to
  check (Kent & Vorperian, 2018, §7 and Table 1).
- Higher [fundamental frequencies](pitch.md) space the harmonics further apart and make formant
  frequencies harder to estimate (Kent & Vorperian, 2018, §6.1). For a child with a fundamental
  frequency of 250 Hz, Kent and Vorperian (2018, §6.1) give about 60 Hz as a rough best case for
  measurement accuracy.
- When the first formant (F1) is close to the fundamental, check the spectrum for evidence of
  F1 away from the first harmonic (Kent & Vorperian, 2018, §6.2).
  Nasalisation can introduce extra peaks near F1 (Kent & Vorperian, 2018, §6.5).
- If two formants appear to merge, compare a spectral slice with the tracks on the spectrogram
  (Kent & Vorperian, 2018, §7). Leave the value [missing](missing_data.md) if the estimate
  remains uncertain (Kent & Vorperian, 2018, §7).

To interpret a change in vowel space area, inspect the positions of the corner vowels
(Kent & Vorperian, 2018, §10.3.1).
A smaller area can result from a shift in just one vowel (Kent & Vorperian, 2018, §10.3.1).

## Vowel normalisation

Differences in vocal tract length affect F1 and F2 across speakers
([Drager & Hay, 2012, p. 17](glmm.md#sources)). See also [speaker intercepts](glmm.md#speaker-intercepts).

Persson and Jaeger (2023, §§2.2–2.3) tested how well a model identified 21 Central Swedish vowels from
17 women. They estimated normalisation parameters on training tokens and tested on other tokens of
the same vowels from the same speakers (Persson & Jaeger, 2023, §2.3.2).

| Treatment of F1 and F2 | Mean accuracy across five folds | Source |
|---|---:|---|
| Frequencies in Hz | 54% | Persson & Jaeger (2023, Figure 6) |
| Conversion to Bark | 54% | Persson & Jaeger (2023, Figure 6) |
| Centring in Hz by speaker | 58% | Persson & Jaeger (2023, Figure 6) |
| Lobanov normalisation | 60% | Persson & Jaeger (2023, Figure 6) |

Reducing variation within vowels need not improve recognition (Persson & Jaeger, 2023, §4.1).
To model human perception, compare predictions with listeners’ responses (Persson & Jaeger, 2023, §4.2).

### Lobanov normalisation

For each speaker and formant, subtract the mean across tokens and divide by the standard deviation
(Persson & Jaeger, 2023, Table 1). The resulting scores have mean zero and standard deviation one
when the original standard deviation is positive. Their ranges can still differ.

The scores depend on which vowels each speaker produced. Suppose one speaker has F1 values of 300, 500 and 700 Hz
and another has 300, 400 and 500 Hz because the open vowels are missing. A token at 500 Hz then scores 0 for the
first and 1 for the second.

This example uses all available F1 measurements per speaker. Missing measurements stay missing.
With fewer than two measurements or no variation, the sample z-score is undefined.

```r
stopifnot(!anyNA(tokens$speaker), all(nzchar(trimws(tokens$speaker))),
          is.numeric(tokens$f1_hz), !any(is.infinite(tokens$f1_hz)))
tokens <- tokens |>
  dplyr::mutate(f1_lobanov = {
    spread <- sd(f1_hz, na.rm = TRUE)
    if (is.na(spread) || spread == 0) NA_real_ else (f1_hz - mean(f1_hz, na.rm = TRUE)) / spread
  }, .by = speaker)
```

## Sources

- [Drager & Hay (2012)](glmm.md#sources) on within and between speaker comparisons.
- Persson, A., & Jaeger, T. F. (2023). Evaluating normalization accounts against the dense vowel space of Central
  Swedish. Frontiers in Psychology, 14, 1165742.
  [doi:10.3389/fpsyg.2023.1165742](https://doi.org/10.3389/fpsyg.2023.1165742).
- Kent, R. D., & Vorperian, H. K. (2018). Static measurements of vowel formant frequencies and bandwidths: A review.
  Journal of Communication Disorders, 74, 74–97.
  [doi:10.1016/j.jcomdis.2018.05.004](https://doi.org/10.1016/j.jcomdis.2018.05.004).
