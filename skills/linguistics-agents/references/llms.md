# Language models as research instruments

If a model supplies labels, transcriptions, stimuli, judgements or responses used as observations, its output is
research data. Log coding assistance in `ai_usage.csv` and research runs in a separate table. Give each run
a stable ID and link it to the relevant analysis and decision.

### With project tools

Copy `assets/ai_instrument.csv` to the project for the research runs.

## Before collecting responses

Confirm that the researcher may send each input to the chosen service. Use invented examples when permissions are
unclear. Define the sampling frame, unit, target language, exclusions, label set and treatment of refusals.
Agree on a separate validation sample before tuning prompts. Save the exact instructions, examples, message order,
template, output schema and prompt version in a file. Keep restricted material in approved storage.

## During collection

Write the run record from the calling code. Save the provider, endpoint, exact model revision when supplied, date,
decoding parameters, seed if supported, software versions and input selection. Record unknown values explicitly.
Keep an immutable record for each request with the input ID, attempt number, raw response, status, truncation,
refusal or error. Separate retries from independent repetitions. Preserve the mapping to the selected response.
Never include access credentials in the research record.

## Validation and replay

Keep parsed values, manual corrections and their reasons separate from raw outputs. Check invalid and missing
responses by condition. Compare with independently coded material using [annotation.md](annotation.md). For
stimuli, check the manipulation and balancing criteria before presenting them to participants.

Reconstruct the analysis from saved responses without contacting a provider. Treat a fresh model call as a new
run with a separate ID. Compare both runs on the same inputs and report changes. Archive only permitted files.
Where responses cannot be distributed, document access and supply a small simulated replay example.
