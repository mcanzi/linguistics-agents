# Contrast coding

For a linear model, choose the [comparisons](contrasts.md) that test the hypotheses
(Schad et al., 2020, Introduction). With three levels and an intercept, two linearly independent
contrasts suffice to estimate all three means (Schad et al., 2020, “What makes a good set of contrasts?”).

## Setting contrasts

In R, `getOption("contrasts")` gives the defaults for unordered and ordered factors
([R manual](https://stat.ethz.ch/R-manual/R-devel/library/stats/html/contrasts.html)).
Set the [factor levels](https://stat.ethz.ch/R-manual/R-devel/library/base/html/factor.html) in the intended
order because treatment coding uses the first as its default reference (Schad et al., 2020, Table 3).

| Comparison for a single factor | R function | Schad et al. (2020) |
|---|---|---|
| Each other level against the first | `contr.treatment()` | Equations 28–29 |
| Each level after the first against its predecessor | `MASS::contr.sdif()` | Equations 23–25 |
| Each level except the last against the average of all level means | `contr.sum()` | Equations 13–14 |
| Linear and higher degree trends | `contr.poly()` | Table 12 |

## From weights to coding

For successive differences, put the weights for each comparison on a row and take the generalised
inverse to obtain the coding (Schad et al., 2020, “Repeated contrasts”). Here the columns of
`comparisons` follow the order low, medium, high.

```r
words$frequency <- factor(words$frequency, levels = c("low", "medium", "high"))
comparisons <- rbind(medium_low = c(-1, 1, 0), high_medium = c(0, -1, 1))
coding <- MASS::ginv(comparisons)
colnames(coding) <- rownames(comparisons)
contrasts(words$frequency) <- coding
```

To recover the weights for each coefficient, invert the full coding matrix including the intercept
(Schad et al., 2020, “Inverting the procedure”). The intercept is essential for treatment coding
(Schad et al., 2020, “The role of the intercept in non-centered contrasts”).

```r
MASS::fractions(solve(cbind(intercept = 1, contrasts(words$frequency))))
```

The first row gives each mean weight 1/3. The next two rows recover the comparisons above.
With means of 500, 450 and 415 ms, the coefficients are 455, −50 and −35 ms.

## Interactions

In a model with two interacting factors, each factor's coefficient describes its effect where
the other is coded zero (Quené & van den Bergh, 2008, equation 11).

For the [reading example](contrasts.md#worked-example), code each factor in table order.
The table gives the coefficients of `rt ~ group * predictability` fitted to the four means.

| Codes for both factors | Intercept | Group | Predictability | Interaction |
|---|---:|---:|---:|---:|
| 0, 1 | 500 ms | 100 ms | 40 ms | 30 ms |
| −0.5, 0.5 | 577.5 ms | 115 ms | 55 ms | 30 ms |
| 1, −1 | 577.5 ms | −57.5 ms | −27.5 ms | 7.5 ms |

With 0 and 1, the group coefficient compares groups on predictable words alone
(Brehm & Alday, 2022, p. 3). With −0.5 and 0.5, it averages the differences across word types
(Schad et al., 2020, “Interactions between contrasts”). Using 1 and −1 reverses both comparisons
and doubles each [step](statistics.md#worked-example), so the interaction coefficient is 30 / 4 ms.

For separate costs, keep both variables as factors and assign contrasts to each before nesting
predictability within group (Schad et al., 2020, Table 21).

```r
contrasts(cells$group) <- c(-0.5, 0.5)
contrasts(cells$predictability) <- c(-0.5, 0.5)
coef(lm(rt ~ group / predictability, data = cells))
```

With one row per cell and the levels in table order, the two costs are 40 and 70 ms.

## Reporting

Of 3,125 papers with categorical predictors that cited one or both of two mixed model papers,
1,069 (34%) described the coding of at least one predictor (Brehm & Alday, 2022, p. 6).
Even an unsuitable coding counted if the authors described it (Brehm & Alday, 2022, p. 6).

Name each scheme or give its matrix, even for defaults (Brehm & Alday, 2022, pp. 11–12).
Explain the intercept and comparisons in words, including any reference level
(Brehm & Alday, 2022, p. 12). Say which tests were additional (Brehm & Alday, 2022, p. 12).

## Sources

- Schad, D. J., Vasishth, S., Hohenstein, S., & Kliegl, R. (2020). How to capitalize on a priori contrasts in linear
  (mixed) models: A tutorial. Journal of Memory and Language, 110, 104038.
  [doi:10.1016/j.jml.2019.104038](https://doi.org/10.1016/j.jml.2019.104038). Read as the
  [author manuscript](https://arxiv.org/pdf/1807.10451v4).
- [Quené & van den Bergh (2008)](glmm.md#sources) on how the coding changes the meaning of the coefficients.
- Brehm, L., & Alday, P. M. (2022). Contrast coding choices in a decade of mixed models. Journal of Memory and Language,
  125, 104334. [doi:10.1016/j.jml.2022.104334](https://doi.org/10.1016/j.jml.2022.104334).
