# Movement and video

A person can [code](annotation.md) a gesture as a beat or an iconic gesture and
use a movement trace to locate its boundaries (Pouw et al., 2020, p. 729).
A judgement of maximum effort can refer to quite different events, such as a
sudden stop or maximum extension (Pouw et al., 2020, p. 724).

## Choosing a method

| Measurement | What the method captures | Pouw et al. (2020) |
|---|---|---|
| Pixel change between frames | Overall movement against a stable background. Changes in lighting can register as movement. | Table 1 and p. 726 |
| Body points from video | Positions of particular body parts in two dimensions, even for several people. | p. 726 |
| Depth camera | The Kinect tracked arm gestures reliably but was less precise than Polhemus or Vicon for finger tapping. | p. 728 |
| Electromagnetic sensors | The Polhemus system tracks points even when they are hidden from view. Metal nearby can distort readings. | p. 727 |
| Optical markers | Multiple cameras locate markers in three dimensions. Markers can disappear from view. | p. 727 |

## Recording and annotation

Speech and video can identify participants ([Bochynska et al., 2023, §4.1.3](privacy.md#sources)).
Discuss sharing when seeking [consent](privacy.md#recordings-and-transcripts)
(Bochynska et al., 2023, Table 3).

- To synchronise a camera and a separate microphone, match the waveforms of a sound
  captured by both (Pouw et al., 2020, p. 729). Camera audio can also link microphones
  that picked up different speakers (Pouw et al., 2020, p. 729, note 3).
- In [ELAN](transcripts.md#file-formats), a speed threshold can suggest gestures for
  an expert to check (Pouw et al., 2020, p. 729). For intervals that coders identify
  independently, check [agreement](agreement.md#units-found-by-the-coders) on the spans
  as well as their labels (Artstein & Poesio, 2008, §4.3).
- Join the speech and movement records by time and use the annotated start and end to
  select observations for each gesture (Pouw et al., 2020, Figure 1 and pp. 732–733).
  For motion sampled at 29.97 Hz and [F0](pitch.md) at 240 Hz, Pouw et al. (2020,
  pp. 730–732) illustrate linear interpolation of positions at the F0 sampling times.
  The original video frames are about 33.4 ms apart (1,000 / 29.97).

## Worked example

Pouw et al. (2020, Figure 2 and p. 735) locate the highest speed and highest F0
within each gesture. This example starts with one gesture and defines the offset
as the time of peak speed minus the time of peak F0. Times are in milliseconds.
The values are invented. Missing F0 indicates an unvoiced interval here.

```r
peak_time <- function(time, value) {
  stopifnot(is.numeric(time), is.numeric(value), length(time) == length(value),
            all(is.finite(time)), !is.unsorted(time, strictly = TRUE),
            any(is.finite(value)), !any(is.infinite(value)))
  peaks <- which(value == max(value, na.rm = TRUE))
  stopifnot(length(peaks) == 1)
  time[peaks]
}

time_ms <- c(0, 40, 80, 120, 160)
speed <- c(1, 4, 3, 2, 1)
f0 <- c(NA, 120, 150, 125, NA)
offset_ms <- peak_time(time_ms, speed) - peak_time(time_ms, f0)
```

### Checks and reporting

The speed maximum precedes the F0 maximum by 40 ms, so the offset is −40 ms.
The example stops on a tied maximum or a series without a finite measurement.
Record the steps and software versions used to produce the result
([Sandve et al., 2013, rule 1](reproducibility.md#sources)).

## Validation

Pouw et al. (2020, p. 734) compared two video methods with a wired sensor in
a dataset of 392 gestures. They report the following estimates for the timing of
peak speed relative to peak F0 (Pouw et al., 2020, Table 2).

| Method | Mean asynchrony | Correlation with the wired estimate |
|---|---:|---:|
| Polhemus sensor | −10 ms | Reference |
| Neural network | 39 ms | .756 |
| Pixel change | −14 ms | .797 |

The neural network and sensor means differ by 49 ms. The pixel change and sensor
means differ by 4 ms. See [agreement on numerical measures](intraclass_correlation.md).

## Sources

- [Artstein & Poesio (2008)](agreement.md#sources)
- [Bochynska et al. (2023)](privacy.md#sources)
- [Sandve et al. (2013)](reproducibility.md#sources)
- Pouw, W., Trujillo, J. P., & Dixon, J. A. (2020). The quantification of gesture–speech synchrony: A tutorial and
  validation of multimodal data acquisition using device-based and video-based motion tracking. Behavior Research
  Methods, 52(2), 723–740. [doi:10.3758/s13428-019-01271-9](https://doi.org/10.3758/s13428-019-01271-9).
