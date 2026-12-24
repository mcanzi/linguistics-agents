# Language models as research instruments

This skill records research runs separately from [coding assistance](transparency.md#the-log).
A model supplies research data when its outputs enter the analysis as observations. For the vectors a
model assigns to words see [word vectors](word_vectors.md).

### With project tools

Copy `assets/ai_instrument.csv` to the project for the research runs.

## Before collecting responses

Check that the researcher [may send the inputs](privacy.md#what-the-model-provider-sees) to the chosen service
(Törnberg, 2024, §8). Explain the choice of model in terms of the task, language coverage, costs, privacy
and reproducibility (Törnberg, 2024, §2).

1. Define the concept before asking the model for labels (Törnberg, 2024, §3).
2. In the [coding manual](annotation.md#coding-manual), define each category, give examples and explain how
   to handle ambiguous cases (Törnberg, 2024, §4). Include an option for uncertainty in the prompt
   (Törnberg, 2024, §5).
3. When adapting a manual for a model, keep the relevant context, definitions and worked examples
   ([Çelebi & Penczynski, 2026, §§7.1–7.2](llm_evaluation.md#sources)).
4. Ask people and the model to code the same small sample (Törnberg, 2024, §3, step 2).
   Discuss disagreements and revise the manual or prompt as needed (Törnberg, 2024, §3, steps 3–5).
5. Evaluate the final instructions on [separate texts](llm_evaluation.md#evaluation-sample)
   (Törnberg, 2024, §6).

## During collection

Keep the model version fixed and record it (Törnberg, 2024, §2). Include the exact prompts in the manual
(Törnberg, 2024, §4). Specify the settings even when using defaults (Törnberg, 2024, §7).
Where the service lets you set the temperature, Törnberg (2024, §7) suggests a low value such as 0 for annotation.

The run record in this skill links the model revision and prompt to the selected inputs, original output,
corrections and validation. Each new run has its own ID.

## Validation and replay

Check [sensitivity to wording and repeated calls](llm_evaluation.md#sensitivity-to-task-design)
(Törnberg, 2024, §9). A provider may withdraw the version used for the study
([Çelebi & Penczynski, 2026, §7.3](llm_evaluation.md#sources)).

When reproducing an analysis this skill uses the saved responses. A new request to the model counts as
another run. For transcripts see [checking automatic transcripts](transcripts.md#automatic-transcripts).

## Sources

- Törnberg, P. (2024). Best practices for text annotation with large language models. Sociologica, 18(2), 67–85.
  [doi:10.6092/issn.1971-8853/19461](https://doi.org/10.6092/issn.1971-8853/19461).
- [Çelebi & Penczynski (2026)](llm_evaluation.md#sources) on adapting a coding manual.
