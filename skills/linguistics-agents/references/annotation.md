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

## Adjudication

Save the final label separately with the adjudicator, reason and references to the original rows. Keep independent
agreement scores from before adjudication. If the manual changes, identify and recode affected units under the new
version. For automated labels also follow [llms.md](llms.md).

### With project tools

The agreement example compares each simulated coder with a rule that marks only the first word of each
utterance as accented.
