# Writing code

Trisovic et al. (2022, RQ 4) tried to run R files from Harvard Dataverse under three versions of R.
They counted a file as successful if it ran under at least one version and excluded timeouts without a success
(Trisovic et al., 2022, Table 1). The success rates were 25% for the original files and 40% after automated
changes to paths, encodings and package loading (Trisovic et al., 2022, RQ 4 and “Code cleaning”).

## Readable code

- Start each program with a short explanation and an example of how to run it (Wilson et al., 2017, 2a).
- Give functions and variables names that describe their purpose (Wilson et al., 2017, 2f).
- Divide the work into short functions with explicit inputs and outputs (Wilson et al., 2017, 2b).
- When several scripts need the same calculation, have them call the same function (Wilson et al., 2017, 2c).
- Look for a maintained library before implementing a method and test it before relying on it
  (Wilson et al., 2017, 2d–2e).

## Package interfaces

List the software the project needs (Wilson et al., 2017, 2g). Record [package versions](software_versions.md)
because an incompatible version can stop a script from running (Trisovic et al., 2022, RQ 5).
Use [relative paths](project.md#folders) so that moving the project does not break references to files
(Trisovic et al., 2022, “Best Practices and Recommendations”). Specify the order in which the scripts run
(Trisovic et al., 2022, RQ 6 and “Best Practices and Recommendations”).

## Checking results

- Provide a small input with a known result so that others can check the program (Wilson et al., 2017, 2i).
- Before sharing, run the analysis in a clean environment to find missing files and dependencies
  (Trisovic et al., 2022, “Best Practices and Recommendations”).
- [Compare the outputs](reproducibility.md#run-and-compare) with the reported results (Trisovic et al., 2022,
  RQ 10). In one rerun a script printed both correlations but failed to save the plot (Trisovic et al.,
  2022, RQ 10).
- Save the data and code behind each [figure](plots.md) (Sandve et al., 2013, rule 7).

## Error handling

This skill requires the agent to stop on failed calculations and report [model warnings](convergence.md).
Tell the researcher which step failed. Never substitute a default value, switch methods without agreement
or change an expected result to make a test pass.

## Scope

This skill limits edits to the agreed task. Check function arguments against the documentation for the
package version in use. Ask before renaming files or restructuring working code.

## Sources

- Trisovic, A., Lau, M. K., Pasquier, T., & Crosas, M. (2022). A large-scale study on research code quality and
  execution. Scientific Data, 9, 60. [doi:10.1038/s41597-022-01143-6](https://doi.org/10.1038/s41597-022-01143-6).
- [Wilson et al. (2017)](project.md#sources) on comments, functions, names and test examples.
- [Sandve et al. (2013)](reproducibility.md#sources) on saving figures and their inputs.
