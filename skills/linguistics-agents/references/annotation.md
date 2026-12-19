# Annotation

Agree on the unit before assigning labels. Two annotators can disagree about where an utterance ends even if
they assign the same label to every shared interval. Evaluate segmentation separately from classification.

## Coding manual

Define each label. Give an example that qualifies, one that narrowly fails to qualify and one that is ambiguous. Specify whether several
labels can apply. Give separate codes for absent, uncertain, inaudible and missing. Record the manual version and keep a
record of training items. Reserve independent items for evaluating agreement.

## Independent passes

Store a row per unit, coder and pass with the source version, stable unit ID, manual version, label and uncertainty.
Keep the original passes unchanged. Check duplicate keys and report units missing from either pass before matching.
For time spans, agree on a boundary tolerance and one-to-one matching rule before looking at disagreements.

Report the cross-tabulation, the number of paired units, unmatched units and the agreement measure with its
denominator. For a binary task include both kinds of disagreement. If using chance correction, specify the
expected agreement model and report an undefined statistic when its denominator is zero. Show results by language
or condition when that comparison was planned.

## Chance agreement

Carletta (1996, sections 2 to 4) shows how the choice of possible boundary sites changes
the agreement calculation. Define those sites before coding. Comparing each coder with a
majority vote that includes their own decisions also changes the question.

Suppose two coders mark 100 possible boundaries. Both mark 5 as present and 85 as absent.
Each marks another 5 that the other misses. Observed agreement is 0.90. Under independent
labelling with each coder's observed category proportions, expected agreement is
0.10² + 0.90² = 0.82. Kappa is (0.90 − 0.82) / (1 − 0.82) ≈ 0.44.
The coders agree on just 5 of the 15 sites where either marked a boundary.

## Reference labels

Ku et al. (2007, sections 3 and 4, table 6) separated detection of an opinion from judgement
of its polarity. Three annotators could agree that an opinion was present while disagreeing
about its polarity. Unanimity and majority voting produced different evaluation sets and
different scores for the same system.

For a comparable task, tabulate the original vote patterns at each stage. State which cases
enter the next stage and how ties are resolved. Report coverage alongside the score. If the
aim is to compare decision rules, distinguish a change of label on the same units from a
change in which units qualify. Retain the disputed cases for inspection.

## Adjudication

Save the final label separately with the adjudicator, reason and references to the original rows. Keep independent
agreement scores from before adjudication. If the manual changes, identify and recode affected units under the new
version. For automated labels also follow [llms.md](llms.md).

### With project tools

The agreement example compares each simulated coder with a rule that marks only the first word of each
utterance as accented.

## Sources

- Carletta, J. (1996). Assessing agreement on classification tasks: The kappa statistic.
  Computational Linguistics, 22(2), 249–254.
  [ACL Anthology J96-2004](https://aclanthology.org/J96-2004/)
- Ku, L.-W., Lo, Y.-S., & Chen, H.-H. (2007). Test collection selection and gold standard
  generation for a multiply-annotated opinion corpus. Proceedings of the 45th Annual Meeting
  of the Association for Computational Linguistics, Demo and Poster Sessions, 89–92.
  [ACL Anthology P07-2023](https://aclanthology.org/P07-2023/)
