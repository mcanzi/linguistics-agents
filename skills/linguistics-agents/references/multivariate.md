# Multivariate data

Principal component analysis (PCA) summarises variation in numeric variables
(Jolliffe & Cadima, 2016, §2a). Cluster analysis groups cases without
preassigned labels (Dalmaijer et al., 2022, p. 2).
For [questionnaire scores](reliability.md#questionnaires), factor analysis can assess
whether one factor explains the relations between items
([McNeish, 2018, Assumption 4](reliability.md#sources)).

## Principal components

The first component is the weighted sum of the centred variables with the greatest variance
among all choices of weights whose squares sum to one (Jolliffe & Cadima, 2016, §2a).
Each subsequent component maximises variance under the same constraint and must be
uncorrelated with earlier components (Jolliffe & Cadima, 2016, §2a).
The weights are loadings and each case’s value on a component is its score
(Jolliffe & Cadima, 2016, p. 3).

- If units can change independently, standardise each variable by subtracting
  its mean and dividing by its standard deviation (Jolliffe & Cadima, 2016, §2c(i)).
  Otherwise changing just one unit can change the components (Jolliffe & Cadima, 2016, p. 6).
- Outliers can have a large influence (Jolliffe & Cadima, 2016, §3c).
  With far more variables than cases, sample components may differ greatly from
  population components (Jolliffe & Cadima, 2016, §2c(iv)).
- The common 70% cutoff for retaining components is subjective (Jolliffe & Cadima, 2016, p. 4).
- A component’s loadings and scores can all reverse sign together across programs
  (Jolliffe & Cadima, 2016, §2a and Figure 1).
- For variation across whole curves, see functional PCA (Jolliffe & Cadima, 2016, §3a).
  For curves with predictors, see [additive models](gamms.md).

### Interpreting loadings

Jolliffe and Cadima (2016, §2b) analysed nine measurements on 88 fossil teeth.
The first component explained 78.8% of the variance and all loadings had the same sign,
suggesting overall size (Jolliffe & Cadima, 2016, Figure 1 and accompanying text).
The second explained 16.7% and contrasted three length measures with height and
width (Jolliffe & Cadima, 2016, §2b).

### Regression on components

PCA summarises variation among the [predictors](collinearity.md) without using
the outcome ([Tomaschek et al., 2018, §5.3.1](collinearity.md#sources)).
In a simulation, regression on the first component gave equal slopes for two standardised
predictors although only one had a nonzero marginal correlation with the outcome
([Tomaschek et al., 2018, §5.3.3](collinearity.md#sources)).
See [prediction on data left out](prediction.md#testing-on-data-left-out).

## Clusters

Distinguish detecting groups, finding their number and assigning individual cases correctly
(Dalmaijer et al., 2022, pp. 25–26). Average silhouette width combines similarity within
clusters and separation between them (Ullmann et al., 2022, §2.2).

### Power to detect groups

Dalmaijer et al. (2022, pp. 21–22 and 25) simulated normal groups with two uncorrelated
variables of unit variance and counted a silhouette score of at least .5 as detection.
They measured separation Δ as the Euclidean distance between group means in standardised
units (Dalmaijer et al., 2022, equation 1).

| Two groups, 40 cases | Power with k-means | Dalmaijer et al. (2022) |
|---|---|---|
| Equal sizes, Δ = 3 | 38% | Table 2 |
| Equal sizes, Δ = 4 | 97% | Table 2 |
| 10% and 90%, Δ = 4 | 53% | Table 2 |

When groups are well separated, Dalmaijer et al. (2022, pp. 19–21) suggest
20 to 30 cases in the smallest expected group.

### Validation

Use only the discovery data to choose preprocessing, algorithm and number of clusters,
keeping validation data separate (Ullmann et al., 2022, §1, Figure 2).
Trying many methods can make the best result look too good (Ullmann et al., 2022, §5).

- To generalise to new cases, validate on other cases measured on the same variables
  (Ullmann et al., 2022, Table 1).
  For a fixed set of cases, use additional variables (Ullmann et al., 2022, Table 1).
- Check whether clusters differ on an external variable omitted from clustering
  (Ullmann et al., 2022, §§2.2 and 3.4.2).
- For k-means, assign new cases to the nearest original centre and also cluster the new cases
  separately (Ullmann et al., 2022, §3.3).
  Compare the two assignments with the adjusted Rand index to assess stability
  (Ullmann et al., 2022, §3.4.4).

For texts, see [topics and clusters](text_measures.md#topics-and-clusters).

## Sources

- Jolliffe, I. T., & Cadima, J. (2016). Principal component analysis: A review and recent developments. Philosophical
  Transactions of the Royal Society A, 374(2065), 20150202.
  [doi:10.1098/rsta.2015.0202](https://doi.org/10.1098/rsta.2015.0202).
- Dalmaijer, E. S., Nord, C. L., & Astle, D. E. (2022). Statistical power for cluster analysis. BMC Bioinformatics, 23,
  205. [doi:10.1186/s12859-022-04675-1](https://doi.org/10.1186/s12859-022-04675-1).
- Ullmann, T., Hennig, C., & Boulesteix, A.-L. (2022). Validation of cluster analysis results on validation data: A
  systematic framework. WIREs Data Mining and Knowledge Discovery, 12(3), e1444.
  [doi:10.1002/widm.1444](https://doi.org/10.1002/widm.1444).
