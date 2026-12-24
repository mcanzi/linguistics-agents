# Visual world studies

In a visual world study, researchers track where participants look as they listen to
speech and view objects, pictures or words (Ito & Knoeferle, 2023, pp. 3461–3462).
A competitor shares a property with the target, such as the first sounds of its name
(Ito & Knoeferle, 2023, pp. 3463 and 3468).

## Design

- When position could explain a preference, show each object equally often at each
  position (Ito & Knoeferle, 2023, p. 3465).
- If the effect depends on naming agreement, consider printed words (Ito & Knoeferle,
  2023, p. 3466). The choice between words and pictures can itself affect the size of
  a competitor effect (Ito & Knoeferle, 2023, p. 3466).
- Omitting the target can make a subtle competitor effect easier to see, at the cost of
  comparing looks across trials (Ito & Knoeferle, 2023, p. 3466).
- After a short preview, check for a preference before the critical window
  (Ito & Knoeferle, 2023, p. 3467).
- For anticipatory looks, allow time between the predictive cue and the target word
  (Ito & Knoeferle, 2023, p. 3467). Define the analysis window before collecting data
  (Ito & Knoeferle, 2023, p. 3467). Some studies shift the window forward by 200 ms
  for saccade planning, though shorter estimates exist (Ito & Knoeferle, 2023, p. 3467).

## Visual world trial records

Report the coordinate system ([Dunn et al., 2024, A7](eye_tracking.md#sources)),
[processing steps](eye_tracking.md#from-samples-to-regions) and [data loss](eye_tracking.md#data-loss)
(Dunn et al., 2024, A11–A12). Report relevant delays between systems (Dunn et al.,
2024, B1). Ito and Knoeferle (2023, p. 3476) illustrate a record with participant,
item, trial, condition, language group, time bin, time relative to word onset and
a binary fixation indicator.

In a 1,000 ms window, looking at A for 600 ms and B for 200 ms gives both objects
a hit but time proportions of .60 and .20 (Ito & Knoeferle, 2023, p. 3465).
For objects shown together, a fixation on one excludes a simultaneous fixation on
the other (Ito & Knoeferle, 2023, p. 3465). Ito and Knoeferle (2023, p. 3471)
compare two characters using `log((agent + 0.5) / (patient + 0.5))`, with each
inspection coded 0 or 1. The log ratio is zero whether the listener inspected both characters or neither.

Suppose 10 valid samples include 3 on the target, 2 on the competitor and 5 elsewhere.
The target accounts for 3/10 of all valid samples and 3/5 of samples on either object. With only background
looks, the first share is zero and the second is undefined.

## Choosing a time course analysis

| Question | Analysis | Ito & Knoeferle (2023) |
|---|---|---|
| Is there a preference over a planned interval? | A [mixed model](mixed_models.md) can account for participant and item variation. | p. 3471 |
| What does the interval average lose? | It hides changes within the window. | p. 3472 |
| Does the predicted rise or fall differ between groups? | Choose growth curve terms for the expected shape. | pp. 3475–3476 |
| Do orthogonal polynomials account for serial dependence? | The growth curve analysis illustrated leaves autocorrelation unmodelled. | p. 3475 |
| Is there a difference somewhere in the window? | In a cluster permutation test, shuffle exchangeable labels within or between participants as the design requires, preserving time order. | pp. 3473 and 3478 |
| How is each cluster tested? | Compare its absolute mass with the distribution of the largest absolute cluster mass from each permutation. | p. 3478, steps 4–5 |
| Do cluster boundaries date an effect? | The test gives no estimate of onset or duration. | p. 3478 |
| Can a specified curve describe each participant? | Before bootstrapping differences of time series, compare individual fits with observations. | p. 3481, step 2 and Figure 7 |
| How do complex trajectories differ? | Plot the [difference between fitted smooths](gamms.md#testing-a-difference) with uncertainty. | Figure 9 |
| How did the authors handle autocorrelation? | They restarted the autoregressive process at each trial and checked residual autocorrelation before and after the change. | p. 3485 |
| Does divergence occur earlier in one group? | Given evidence of an effect, bootstrap the first sustained divergence and compare its timing across groups. | pp. 3486–3487 |

## Sources

- [Dunn et al. (2024)](eye_tracking.md#sources)
- Ito, A., & Knoeferle, P. (2023). Analysing data from the psycholinguistic visual-world paradigm: Comparison of
  different analysis methods. Behavior Research Methods, 55, 3461–3493.
  [doi:10.3758/s13428-022-01969-3](https://doi.org/10.3758/s13428-022-01969-3)
