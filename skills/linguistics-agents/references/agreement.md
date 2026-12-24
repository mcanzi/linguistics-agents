# Agreement between coders

To test whether other coders can reproduce the labels, have them apply the same written instructions
[independently](annotation.md#independent-passes) (Artstein & Poesio, 2008, §4.1.1).
Calculate agreement before adjudication ([Klie et al., 2024, §3.1, Figure 2](annotation.md#sources)).
Even coders who agree can make the same mistake (Artstein & Poesio, 2008, §2.1).
See also [automatic coding](automatic_coding.md), [repeated model runs](llm_evaluation.md#sensitivity-to-task-design)
and [reliability of scores](reliability.md).

## Choosing a measure

| Task | Measure | Source |
|---|---|---|
| Two coders, one category per item, chance agreement based on each coder’s own use of the categories | Cohen’s κ | Artstein & Poesio, 2008, §2.4.3 |
| Two coders with a common distribution for chance agreement | Scott’s π | Artstein & Poesio, 2008, §2.4.2 |
| The same number of coders randomly sampled for each item | Fleiss’s κ | [Klie et al., 2024, §3.3.3](annotation.md#sources) |
| Missing judgements, ordered categories or unequal costs of disagreement | Krippendorff’s α with a distance appropriate to the labels | Artstein & Poesio, 2008, §2.6.1 |
| Coders identify [spans](#units-found-by-the-coders) | Unitising α | Artstein & Poesio, 2008, §4.3.2 |
| Numerical measurements | [Intraclass correlation](intraclass_correlation.md) | [Klie et al., 2024, §3.3.3](annotation.md#sources) |

## Chance agreement

Chance agreement depends on the number of categories and how often the coders use them (Carletta, 1996, §2).
A table of one coder’s labels against the other’s can reveal disagreements on rare categories
(Artstein & Poesio, 2008, §5.3). In a binary task with an odd number of coders, more than half of all
votes pooled across coders must match the majority on their respective items (Carletta, 1996, §2).

- Include examples from every domain where the [manual](annotation.md#coding-manual) will be used
  (Artstein & Poesio, 2008, §4.1.1).
- For a subset, plan the sample size for the coefficient and precision required
  ([Klie et al., 2024, §5.9](annotation.md#sources)).
  For κ or α near .80 and a 95% confidence interval extending .05 either side, Klie et al.
  ([2024, §5.9](annotation.md#sources)) give roughly 500 items as a starting point.
- Report the sample size, who coded the items, how many judgements each item received, why the measure
  fits the task and a confidence interval ([Klie et al., 2024, §6, Agreement](annotation.md#sources)).
- Set a target before coding using a pilot or comparable studies
  ([Klie et al., 2024, §6, Agreement](annotation.md#sources)).

## Worked example

Suppose two coders decide whether a rare category is present in 100 units. Both say yes to 5 and no to 85.
Each says yes to another 5 that the other rejects. Observed agreement is 90%, yet both mark only 5 of
the 15 units that either marks. Using each coder’s proportions (Artstein & Poesio, 2008, §2.4.3),
chance agreement is 0.10² + 0.90² = 0.82. Cohen’s κ is (0.90 − 0.82) / (1 − 0.82) ≈ 0.44.

Artstein and Poesio (2008, Table 4) give an example with 88 matches in 100 utterances.
Six disagreements pair a statement with a request for information and six pair a check with a request
(Table 4). Giving the first kind weight 1 and the second 0.5 yields observed disagreement of 0.09
(Artstein & Poesio, 2008, §2.7.2). Expected disagreement is 0.4879 (Table 6), so α ≈ 0.816.

## Units found by the coders

For discourse boundaries, counting possible sites at every word or only at clause boundaries changes
the agreement expected by chance (Carletta, 1996, §3). For spans, check agreement on which stretches
to mark as well as on their labels (Artstein & Poesio, 2008, §4.3).
The version of unitising α in Artstein and Poesio (2008, §4.3.2) allows partial overlap between
coders’ spans but assumes that spans from a single coder do not overlap.

## Sources

- Artstein, R., & Poesio, M. (2008). Inter-coder agreement for computational linguistics. Computational Linguistics,
  34(4), 555–596. [doi:10.1162/coli.07-034-R2](https://doi.org/10.1162/coli.07-034-R2)
- Carletta, J. (1996). Assessing agreement on classification tasks: The kappa statistic. Computational Linguistics,
  22(2), 249–254. [ACL Anthology J96-2004](https://aclanthology.org/J96-2004.pdf)
- [Klie et al. (2024)](annotation.md#sources) on sample size, intervals and thresholds.
