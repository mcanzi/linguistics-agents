# Estimating power by simulation

Ask the researcher for the smallest effect of interest, its scale, the decision criterion and the resources
available. Identify the source of each assumption. Separate pilot estimates from values chosen for sensitivity
analyses. Record the choices before simulating.

1. Recreate the planned design, including item lists, counterbalancing, repeated observations and clustering.
   Vary participant and item counts separately. Check that the design can estimate the planned contrast.
2. Simulate outcomes on the model's scale. Include the planned random effects and correlations, residual variation,
   missingness and exclusions. Save a master seed and a unique replicate ID for each design and scenario.
3. Run the exact analysis and decision rule planned for the study, including any model simplification and
   multiplicity adjustment. Save one row per replicate with the estimate, decision and fit status.
4. Report the proportion of all attempts that detected the effect and the proportion of fits that failed.
   If you also report the detection rate among successful fits, give its denominator.
   For independent simulations, report the Monte Carlo standard error
   `sqrt(p * (1 - p) / n)` using the denominator of the rate. Choose the number of replicates for adequate precision.
5. Repeat under the null to estimate false positives. Check the effect of smaller slopes, greater variability
   and higher attrition. Present the design choices to the researcher with uncertainty and cost.

Keep the simulation code, parameter table, result summaries and agreed sample size with the registration.
Label simulations performed after collection as sensitivity analyses.
