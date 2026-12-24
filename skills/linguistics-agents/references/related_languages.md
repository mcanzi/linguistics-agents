# Related languages

In a comparison across languages, account for shared ancestry
([Winter & Grice, 2021, §3.3](related_observations.md#sources)) and geographic dependence
(Winter & Grice, 2021, §3.2). See [feature tables](crosslinguistic_data.md) for recording each value
and its source.

## Sampling languages

Guzmán Naranjo and Becker (2022, §7.4) recommend sampling across as many families and
areas as possible and keeping related languages when the model accounts for dependence.
Their estimates varied widely across random samples of 100 languages (Guzmán Naranjo
& Becker, 2022, §6.4). A family intercept alone misses differences in relatedness
within a family (Winter & Grice, 2021, §3.3).

## Word order and affix position

Guzmán Naranjo and Becker (2022, §4.1) compared verb and object order with five degrees
of affix preference, from strongly suffixing to strongly prefixing, in 780 languages.
They used approximate leave-one-out cross-validation to estimate how well each model
predicted affix preference for a language left out (Guzmán Naranjo & Becker, 2022, §5.5).
Higher expected log predictive density (ELPD) indicates better prediction (Guzmán
Naranjo & Becker, 2022, §6.3).

| Controls alongside word order | ELPD difference from the first model | Standard error | Guzmán Naranjo & Becker (2022) |
|---|---:|---:|---|
| Family tree and a separate spatial surface per macroarea | 0 | Reference | Table 5, model 1 |
| Family and macroarea intercepts | −55.7 | 10.5 | Table 5, model 5 |
| Family intercepts | −55.9 | 10.7 | Table 5, model 6 |
| None | −221.1 | 14.5 | Table 5, model 8 |

Without controls, word order appeared to predict affix preference more strongly and
the intervals were narrower (Guzmán Naranjo & Becker, 2022, §6.2).
With the tree and spatial surfaces, the estimated association was weak and uncertain
(Guzmán Naranjo & Becker, 2022, §5.2). Related languages often occur near each other,
so the tree can absorb some of the spatial variation if the model omits location
(Guzmán Naranjo & Becker, 2022, pp. 651–652).

## Model formula

Guzmán Naranjo and Becker (2022, §4.2.2) used the smallest groups above the tips of
the Glottolog 4.3 tree as microfamilies. The intercepts of more closely related
microfamilies covary more strongly (Guzmán Naranjo & Becker, 2022, Table 1 and p. 626).
Their separate Gaussian processes for centred longitude and latitude assume little
contact across macroareas (Guzmán Naranjo & Becker, 2022, §5.1). A single location
per language can miss contact through a widely spoken lingua franca (Guzmán Naranjo
& Becker, 2022, §7.3).

The [ordinal model](ordinal_models.md) formula follows Guzmán Naranjo and Becker
(2022, p. 633, note 29).

```r
library(brms)
model <- bf(
  affixes ~ word_order + gp(longitude, latitude, by = macroarea) +
    (1 | gr(microfamily, cov = tree)),
  family = cumulative("logit")
)
```

Use a factor for `macroarea` to fit [one surface per level](https://paulbuerkner.com/brms/reference/gp.html).
The process treats degrees as distances on a flat map. Ten degrees of longitude span about 1,110 km at the equator
and 560 km at 60° latitude.
In [brms](https://paulbuerkner.com/brms/reference/gr.html), pass the covariance matrix
as `data2 = list(tree = tree)` with row names matching the levels of `microfamily`.
For this analysis, the authors used a normal [prior](bayesian.md#reporting) with mean 1
and standard deviation 0.1 on the phylogenetic standard deviation to limit overfitting
for isolates (Guzmán Naranjo & Becker, 2022, p. 633, note 30).

## Simulated comparisons of nations

Claessens et al. (2023, Methods, “Simulations”) simulated data for 236 nations with a true
correlation of zero after accounting for dependence. With strong spatial autocorrelation
in both variables, 77% of regressions without controls gave false positives (Claessens
et al., 2023, Figure 3). The rate fell to 35% with continent fixed effects and 23% with
a spatial Gaussian process (Claessens et al., 2023, p. 5).

In a separate simulation with strong dependence due to shared cultural ancestry, the rate
was 36% without controls and 32% with fixed effects for the language family of each
nation’s majority language (Claessens et al., 2023, pp. 5–6 and Figure 4).
Allowing national intercepts to covary with linguistic proximity reduced that rate to
near the nominal 5% (Claessens et al., 2023, Figure 4).

## Sources

- [Winter & Grice (2021)](related_observations.md#sources) on families and areas.
- Claessens, S., Kyritsis, T., & Atkinson, Q. D. (2023). Cross-national analyses require additional controls to account
  for the non-independence of nations. Nature Communications, 14, 5776.
  [doi:10.1038/s41467-023-41486-1](https://doi.org/10.1038/s41467-023-41486-1).
- Guzmán Naranjo, M., & Becker, L. (2022). Statistical bias control in typology. Linguistic Typology, 26(3), 605–670.
  [doi:10.1515/lingty-2021-0002](https://doi.org/10.1515/lingty-2021-0002)
