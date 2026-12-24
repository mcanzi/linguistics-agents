# Evaluating language models

For text annotation, test the final prompt against human judgements on texts kept out of prompt development
([Törnberg, 2024, §6](llms.md#sources)). See [choosing a model and writing the prompt](llms.md#before-collecting-responses).

## Evaluation sample

- Include enough examples to assess uncommon categories ([Törnberg, 2024, §6](llms.md#sources)).
  Always answering A gives 90% accuracy when 90% of the cases have label A, even though it misses every
  other label ([Törnberg, 2024, §6](llms.md#sources)).
- Consider precision and recall alongside accuracy ([Törnberg, 2024, §6](llms.md#sources)).
  [Agreement between people](agreement.md) gives a comparison for tasks that people also find difficult
  ([Törnberg, 2024, §6](llms.md#sources)).
- Test languages separately when performance may differ between them ([Törnberg, 2024, §6](llms.md#sources)).
  Inspect errors for patterns that could affect the analysis ([Törnberg, 2024, §6](llms.md#sources)) and
  account for them in a [regression on the codes](automatic_coding.md#regression-with-automatic-codes).
- A public set of labelled texts may have been part of the model’s training data even if the researcher kept
  it out of prompt development ([Törnberg, 2024, §10](llms.md#sources)). If only some of the study texts were
  in the training data, validate those subsets separately where possible
  ([Törnberg, 2024, §10](llms.md#sources)).

## Sensitivity to task design

Repeat the same prompt on the same inputs to check whether the model repeats its decisions
([Törnberg, 2024, §9](llms.md#sources)). To test sensitivity to wording, run several paraphrases on a subset
and compare [agreement](agreement.md#chance-agreement) across versions ([Törnberg, 2024, §9](llms.md#sources)).

Çelebi and Penczynski (2026, §5.3) varied the information in the prompt while keeping the items and models
the same across comparisons. With the same model, adding worked examples to detailed instructions
raised accuracy by 14 percentage points for identifying promises and by 0.7 points for one of the
strategic reasoning tasks (Çelebi & Penczynski, 2026, Table 5). Formatting changes had no consistent
direction across the tasks and models (Çelebi & Penczynski, 2026, §6.2).

### Which items counted?

Çelebi and Penczynski (2026, §4) scored only items on which two people agreed. With the full coding manual
and examples, accuracy ranged from 68.2% to 88.2% across the twelve combinations of task and model
(Çelebi & Penczynski, 2026, Table 6). See how [reference labels](annotation.md#reference-labels) affect
which cases enter a score.

## Worked example

Where does an opinion classifier lose cases? Suppose the reference set contains 20 opinions. A model detects 15 and
assigns the correct polarity to 12 of those.

| Question | Calculation |
|---|---|
| How often is polarity correct among detected reference opinions? | 12 / 15 = 80% |
| How many reference opinions are both detected and labelled correctly? | 12 / 20 = 60% |

### Checks and reporting

Of the 20 reference opinions, 12 have the correct label, three have the wrong polarity and five were missed.
A false alarm is a detection on an input with no reference opinion. Its count is unknown in this example.

## Sources

- Çelebi, C., & Penczynski, S. P. (2026). Much ado about prompting: LLM classification of text messages from
  experiments. PLOS One, 21(8), e0354757.
  [doi:10.1371/journal.pone.0354757](https://doi.org/10.1371/journal.pone.0354757).
- [Törnberg (2024)](llms.md#sources) on stability across prompts and runs.
