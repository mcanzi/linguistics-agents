# Plots

Four data sets can have nearly identical means, variances and correlations even when one shows
a curve and another depends on a single point (Hehman & Xie, 2021, Figure 1).

## Choosing a plot

Choose a plot that shows the comparison you want readers to make (Hehman & Xie, 2021, p. 4).
Consider the outcome, sample size and whether observations are [paired](related_observations.md)
(Weissgerber et al., 2015, p. 7).

| Comparison | Plot | Hehman & Xie (2021) |
|---|---|---|
| Distributions across groups | Raincloud plot with individual points, density and a summary per group | Figure 5 |
| Group means at many times | Heat map with one tile per group and time | Figure 6 |
| Response proportions | Bars side by side for individual proportions, stacked for the composition of each group | pp. 9–10, Figures 7–8 |
| Proportions over many weeks | A separate line for each response | Figure 9 |
| Two continuous variables | Scatterplot with a fitted line and confidence band | Figure 10 |
| Too many overlapping points to see the pattern | Density contours or a random sample of points | p. 13, Figure 11 |
| Relationships within participants | A thin fitted line per participant and a thicker line for the pooled fit | p. 16, Figure 12 |

## Showing the design

- In small samples, show individual values (Weissgerber et al., 2015, p. 6).
  Similar bars for group means can hide an outlier or a possible second peak
  (Weissgerber et al., 2015, Figure 1).
- For paired measurements, join each pair and plot the differences separately to show how
  consistently people change (Weissgerber et al., 2015, Figure 2).
  The median of the differences can differ from the difference between medians
  (Weissgerber et al., 2015, Box 1).
- The standard deviation describes the spread of the observations and the standard error of
  the mean describes the precision of the mean (Weissgerber et al., 2015, pp. 4–5).
  In their Figure 3, error bars showing one standard error make groups look further apart
  than bars showing one standard deviation (Weissgerber et al., 2015).

## Colour

- Choose distinct colours for categories (Hehman & Xie, 2021, Figure 4).
  For continuous values, equal steps in the data should look equally far apart on the
  colour scale (Crameri et al., 2020, Figure 4).
- Use a diverging palette for changes on either side of zero (Crameri et al., 2020, Figure 6).
  Include the colour scale in the figure (Crameri et al., 2020, p. 6).
- Rainbow scales can introduce apparent boundaries and hide small changes
  (Crameri et al., 2020, p. 2). Red and green of similar lightness can be hard to distinguish
  (Crameri et al., 2020, p. 8). The sequential palettes viridis and cividis retain their order
  in greyscale and in simulations of impaired colour vision (Crameri et al., 2020, Figure 2).

## Worked example

Here `trials` contains one row per retained [response time](response_times.md) in milliseconds.
Each participant has data in both conditions. This example adapts the paired plot in
Weissgerber et al. (2015, Figure 2) to participant means.

```r
library(ggplot2)

stopifnot(is.numeric(trials$rt_ms), all(is.finite(trials$rt_ms)))
means <- aggregate(rt_ms ~ participant + condition, data = trials, FUN = mean,
                   na.action = na.fail)
means$condition <- factor(means$condition)
stopifnot(nlevels(means$condition) == 2, all(table(droplevels(means)$participant) == 2))

figure <- ggplot(means, aes(condition, rt_ms)) +
  geom_line(aes(group = participant), colour = "grey70") +
  geom_point(colour = "grey40") +
  stat_summary(fun = mean, geom = "point", size = 4, shape = 18) +
  labs(x = "Condition", y = "Mean response time (ms)") +
  theme_minimal()
figure
```

Each line joins one participant's two means. The diamonds show the mean over participants
in each condition (`ggplot2` help for `geom_line` and `stat_summary`).
Save the data behind the [figure](code.md) ([Sandve et al., 2013, rule 7](reproducibility.md#sources)).

## Sources

- Hehman, E., & Xie, S. Y. (2021). Doing better data visualization. Advances in Methods and Practices in Psychological
  Science, 4(4), 1–18. [doi:10.1177/25152459211045334](https://doi.org/10.1177/25152459211045334).
- Weissgerber, T. L., Milic, N. M., Winham, S. J., & Garovic, V. D. (2015). Beyond bar and line graphs: Time for a new
  data presentation paradigm. PLOS Biology, 13(4), e1002128.
  [doi:10.1371/journal.pbio.1002128](https://doi.org/10.1371/journal.pbio.1002128).
- Crameri, F., Shephard, G. E., & Heron, P. J. (2020). The misuse of colour in science communication. Nature
  Communications, 11, 5444. [doi:10.1038/s41467-020-19160-7](https://doi.org/10.1038/s41467-020-19160-7).
