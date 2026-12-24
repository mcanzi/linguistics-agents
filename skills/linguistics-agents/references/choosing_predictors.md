# Choosing predictors

To estimate a causal effect, choose controls for one effect at a time (Wysocki et al., 2022, p. 2).
The coefficients of those controls may tell you little about their own total effects
(Wysocki et al., 2022, p. 12). For [prediction](prediction.md), a different question is whether
a new measure improves on the predictors already in use (Wysocki et al., 2022, Box 3).

## Drawing the assumptions

Draw an arrow from each assumed cause to its effect (Rohrer, 2018, manuscript pp. 7–8).
Include common causes of any two variables in the graph, even if unmeasured
(Rohrer, 2018, manuscript p. 12). Separate measurements taken at different times if an
earlier value could be a confounder and a later one a mediator (Wysocki et al., 2022, Box 1).

### Estimating the total effect of X on Y

The same correlations can arise under different causal assumptions (Wysocki et al., 2022, p. 7).

| Assumed path | Consequence for adjustment |
|---|---|
| X ← C → Y | Adjusting for the common cause C blocks this path (Wysocki et al., 2022, Figure 3a). |
| X ← U → C → Y | Even when U is unmeasured, adjusting for C blocks this path (Wysocki et al., 2022, Figure B1). |
| X → C → Y | Adjusting for the mediator C removes the part of the effect transmitted through C (Rohrer, 2018, manuscript Figure 6). |
| X → C ← Y | Adjusting for the common effect C, a collider, can create an association between X and Y (Wysocki et al., 2022, Figure 3d). |

Check all paths together, since the same variable can be a collider on one path and a confounder
on another (Rohrer, 2018, manuscript pp. 31–32). In Rohrer’s example (2018, manuscript Figure 2),
adjusting for grades blocks the path education ← grades ← intelligence → income but leaves
education ← intelligence → income open.

Selection can also amount to adjustment (Rohrer, 2018, manuscript pp. 22–25). If intelligence
and grit both affect whether someone finishes a questionnaire, analysing only [complete
responses](missing_data.md) can induce an association between the two traits
(Rohrer, 2018, manuscript p. 26).

### With project tools

Record the graph, unmeasured variables and choice of predictors in `decisions.md`.

## Adjusting for a variable

- A linear term can leave confounding if the control variable affects both X and Y along
  [curves](gamms.md) (Rohrer, 2018, manuscript pp. 15–16).
- [Measurement error](reliability.md) in a control variable can leave part of the confounding
  in place (Rohrer, 2018, manuscript pp. 17–18).
- When estimating a direct effect, check whether adjusting for the mediator opens a path
  through a common cause of the mediator and outcome, even if X was randomised
  (Rohrer, 2018, manuscript pp. 28–31).

See also [correlated predictors](collinearity.md) and [combining measures](multivariate.md).

## Reporting

Explain the causal assumptions behind the controls (Wysocki et al., 2022, Table 1).
If plausible graphs require different controls, present competing estimates or explain
which graph your interpretation depends on (Wysocki et al., 2022, Table 1).
Make the unadjusted and adjusted coefficients available (Wysocki et al., 2022, p. 12).
If no available set of controls removes the bias, acknowledge it when reporting the
adjusted estimate (Wysocki et al., 2022, Table 1).

## Sources

- Rohrer, J. M. (2018). Thinking clearly about correlations and causation: Graphical causal models for observational
  data. Advances in Methods and Practices in Psychological Science, 1(1), 27–42.
  [doi:10.1177/2515245917745629](https://doi.org/10.1177/2515245917745629). Read as the
  [author manuscript](https://doi.org/10.31234/osf.io/t3qub).
- Wysocki, A. C., Lawson, K. M., & Rhemtulla, M. (2022). Statistical control requires causal justification. Advances in
  Methods and Practices in Psychological Science, 5(2), 1–19.
  [doi:10.1177/25152459221095823](https://doi.org/10.1177/25152459221095823).
