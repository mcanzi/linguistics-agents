# Word frequency and lexical decision time


Do simulated participants respond faster to more frequent words? For
this exercise we designated P01 as a training participant and excluded
40 trials. The remaining 760 responses came from 19 participants who
each saw 40 words.

We fitted the model by restricted maximum likelihood with lme4 2.1.0 in
R. The README gives the R version used for the reference results.
Intercepts varied by participant and word. Frequency varied within
participants, so its slope could also vary by participant.

`log(rt) ~ freq_c + (1 + freq_c | participant) + (1 | word)`

|             | Estimate | Std. Error |  t value |
|:------------|---------:|-----------:|---------:|
| (Intercept) |   6.4857 |     0.0299 | 217.2319 |
| freq_c      |  -0.0433 |     0.0074 |  -5.8829 |

| Group       | Term                   | Statistic   |   Value |
|:------------|:-----------------------|:------------|--------:|
| word        | (Intercept)            | SD          |  0.0380 |
| participant | (Intercept)            | SD          |  0.1269 |
| participant | freq_c                 | SD          |  0.0258 |
| participant | (Intercept) and freq_c | Correlation | -0.6288 |
| Residual    | Residual               | SD          |  0.0749 |

The restricted log likelihood was 787.38. To assess sensitivity to the
exclusion, we fitted the same model again with P01. At zero random
effects, the predicted change in reaction time for a tenfold increase in
frequency was -4.23% without P01 and -4.32% with P01. We checked both
fits for convergence and singularity. The exercise did not include
residual diagnostics or a population test.
