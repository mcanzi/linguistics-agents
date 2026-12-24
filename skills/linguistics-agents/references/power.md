# Estimating power by simulation

Ask the researcher which [effect](effect_sizes.md) the study needs to detect and what resources are available.
Selecting significant findings from studies with low power can inflate the effect used to plan a
[replication](replication.md) ([Vasishth & Gelman, 2021, §1.2](effect_sizes.md#sources)).
One option is to plan for the smallest effect worth detecting, expressed on the model’s scale
(Kumle et al., 2021, pp. 2532–2533).

## Simulation design

1. Set a power target for each [planned test](contrasts.md#from-means-to-contrasts)
   (Kumle et al., 2021, p. 2540).
2. Use independent data to estimate the model parameters (Kumle et al., 2021, p. 2530).
   Without suitable data, justify the assumed effects and variances and try a range of plausible values
   (Kumle et al., 2021, pp. 2535–2537).
3. Simulate datasets for the proposed design, fit the model to each and count the proportion of simulations
   in which the test rejects the null (Kumle et al., 2021, Figure 1 and p. 2532).
   Kumle et al. (2021, p. 2540) recommend at least 1,000 repetitions for the final estimate.
   For example, their estimate of 16.7% power came from 1,000 simulations with 11 warnings and no errors
   (Kumle et al., 2021, Table 2).
4. Report the assumptions, including the effect sizes, the chosen sample sizes and the estimated power
   (Kumle et al., 2021, p. 2541).
   Power calculated from the observed effect in the same study adds no information to its p value
   (Kumle et al., 2021, p. 2530).

## Comparing analysis plans

Compare false positive rates as well as power
([Barr et al., 2013, “Performance metrics”](mixed_models.md#sources)).
A test that rejects too often under the null
can appear more powerful ([Barr et al., 2013, “Performance metrics”](mixed_models.md#sources)).

Quené and van den Bergh (2008, pp. 417–419) simulated 500 datasets with a condition effect
and 500 without, with unequal variances and a violation of sphericity. At a nominal 5%, requiring
significance in both participant and item ANOVAs gave 95% power and 14% false positives
(Quené & van den Bergh, 2008, Figure 1). The [crossed mixed model](mixed_models.md) gave
88.6% power and 4.8% false positives (Quené & van den Bergh, 2008, Figure 1).

## Participants and items

Vary participant and item counts together (Kumle et al., 2021, Figure 4).
When the condition effect varies across items, adding participants alone can leave power below the target
(Westfall et al., 2014, Figure 7).

In the fully crossed design each participant responds to every item in both conditions
(Westfall et al., 2014, Table 1). For d = 0.5 with 10% of the variance due to item slopes,
eight items give at most about 50% power even with unlimited participants
(Westfall et al., 2014, Figures 2 and 7).

- If the number of responses per participant is fixed, [counterbalancing](experiments.md#counterbalancing)
  twice as many items, each seen once, usually gives more power than showing each item twice
  (Westfall et al., 2014, “A comparison of crossed designs”).
- For long trials, one option is to divide the items into comparable blocks and randomly assign each
  participant one block (Westfall et al., 2014, Table 3).
- For a [replication](replication.md) with few original items, consider adding items from the same
  population (Westfall et al., 2014, “Maximum attainable power”).

## Checking the decision rule

For four [reading measures](reading_studies.md#multiple-measures), von der Malsburg and Angele
(2017, pp. 121–123) simulated shared fixations and fitted a model per measure with participant
and item intercepts. They compared three rules for declaring an effect across measures
(von der Malsburg & Angele, 2017, Table 3 and Figure 4).

For nonzero effects their detection rates count significant results in the correct direction
(von der Malsburg & Angele, 2017, p. 125, note 4).
With a true effect of 2.5 ms, 15% of significant results had the wrong sign
(von der Malsburg & Angele, 2017, p. 129, Figure 8).
Even when the sign was correct, significant estimates tended to exaggerate small effects
(von der Malsburg & Angele, 2017, Figure 9).

## Sources

- [Vasishth & Gelman (2021)](effect_sizes.md#sources) on planning from published estimates.
- [Barr et al. (2013)](mixed_models.md#sources) on comparing tests.
- [Quené & van den Bergh (2008)](glmm.md#sources), Monte Carlo simulations and figure 1.
- Westfall, J., Kenny, D. A., & Judd, C. M. (2014). Statistical power and optimal design in experiments in which samples
  of participants respond to samples of stimuli. Journal of Experimental Psychology: General, 143(5), 2020–2045.
  [doi:10.1037/xge0000014](https://doi.org/10.1037/xge0000014)
- [von der Malsburg & Angele (2017)](reading_measures.md#sources) on detection rates across reading
  measures.
- Kumle, L., Võ, M. L.-H., & Draschkow, D. (2021). Estimating power in (generalized) linear mixed models: An open
  introduction and tutorial in R. Behavior Research Methods, 53(6), 2528–2543.
  [doi:10.3758/s13428-021-01546-0](https://doi.org/10.3758/s13428-021-01546-0).
