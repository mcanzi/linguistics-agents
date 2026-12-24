# Timing of turns

When does the next speaker start relative to the end of the previous speaker’s speech?
For two map tasks, Heldner and Edlund (2010, §§3.1–3.2) identified changes of speaker from
the timing of speech on each channel.
See [time stamps and transcription](transcripts.md#file-formats).

## Gaps and overlaps

Subtract the end time of the first speaker’s speech from the start time of the second speaker’s speech
(Heldner & Edlund, 2010, §3.2). A positive interval is a gap and a negative one an overlap
(Heldner & Edlund, 2010, §2.1).

Who speaks alone before and after the interval? In the procedure of Heldner and Edlund (2010, Figure 1),
the answer determines which intervals count as changes of speaker.

| Before | During | After | Classification |
|---|---|---|---|
| A | Silence | B | Gap (Heldner & Edlund, 2010, Figure 1) |
| A | Silence | A | Pause (Heldner & Edlund, 2010, Figure 1) |
| A | Both | B | Overlap with speaker change (Heldner & Edlund, 2010, Figure 1) |
| A | Both | A | Overlap without speaker change (Heldner & Edlund, 2010, Figure 1) |

In two map tasks, Heldner and Edlund (2010, §3.2) joined stretches of speech on one channel across silences
shorter than 180 ms to avoid counting stop closures as pauses. Their shortest measurable pause was 180 ms,
but they could measure gaps as short as 10 ms (Heldner & Edlund, 2010, Figure 2).

For long recordings, check automatic counts of conversational turns against
[human annotation](annotation.md#samples-from-long-recordings) when studying a new population
([Casillas & Cristia, 2019, §§3.3.1 and 5](annotation.md#sources)).
Record how you derived the intervals from the original files
([Wilson et al., 2017, 1a and 1e](project.md#sources)).

## Worked example

How much does the mean change when you include overlaps? The intervals for the Spoken Dutch
Corpus came from manually checked word boundaries (Heldner & Edlund, 2010, §3.1).

| Intervals | Number | Mean (ms) | Median (ms) | Source |
|---|---:|---:|---:|---|
| Gaps | 25,844 | 424 | 318 | Heldner & Edlund (2010, Table 4) |
| Overlaps | 17,361 | −610 | −470 | Heldner & Edlund (2010, Table 4) |
| All, including 169 zeros | 43,374 | 8 | 111 | Heldner & Edlund (2010, Table 4) |

The two means for gaps alone and all intervals differ by 416 ms.
For gaps alone, the long right tail pulls the mean up, so the median better describes a typical gap
(Heldner & Edlund, 2010, §4.1).

When you have both gaps and overlaps, plot the signed intervals on one linear scale
(Heldner & Edlund, 2010, §4.1). Plotting their absolute durations on separate log scales and joining
the plots produced two apparent peaks where the original distribution had one
(Heldner & Edlund, 2010, Figures 3 and 4).

## Sources

- Heldner, M., & Edlund, J. (2010). Pauses, gaps and overlaps in conversations. Journal of Phonetics,
  38(4), 555–568. [doi:10.1016/j.wocn.2010.08.002](https://doi.org/10.1016/j.wocn.2010.08.002).
- [Casillas & Cristia (2019)](annotation.md#sources) on checking counts.
- [Wilson et al. (2017)](project.md#sources) on keeping a record of data processing.
