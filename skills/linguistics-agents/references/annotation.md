# Annotation

Do different people apply the [coding manual](#coding-manual) in the same way? Do their labels capture
what the study aims to measure? Klie et al. (2024, §3) distinguish these questions about reliability
and validity. See [agreement](agreement.md), [automatic coding](automatic_coding.md),
[gesture and sign](movement.md) and [qualitative research](qualitative.md).

## Coding manual

For text annotation, define each category, give examples and explain how to handle ambiguous cases
([Törnberg, 2024, §4](llms.md#sources)). For a manual that also guides a language model, specify which
cases fall just inside or outside the category ([Çelebi & Penczynski, 2026, §7.2](llm_evaluation.md#sources)).

1. Try the manual on a small sample that includes difficult cases (Klie et al., 2024, §3.1).
2. Train annotators, including experts, before and during coding (Klie et al., 2024, §6, Annotator management).
3. Code in batches and use the annotators’ feedback and disagreements to revise the manual
   (Klie et al., 2024, §6, Annotation process).
4. If the rules change, check which earlier labels need revision (Klie et al., 2024, §3.4).

### With project tools

Start from the [annotation manual template](../assets/annotation_manual.md).

## Independent passes

Have several people label the same units independently using the same written instructions
([Artstein & Poesio, 2008, §4.1.1](agreement.md#sources)).
Calculate [agreement](agreement.md) on their individual labels before resolving disagreements
(Klie et al., 2024, §3.1, Figure 2). A table of one coder’s labels against another’s shows which
categories they confuse (Klie et al., 2024, §6, Quality estimation).

For example, two coders may both mark a name as a place, but one marks “York” and the other “New York”.
For spans, [unitising agreement](agreement.md#units-found-by-the-coders) takes account of the overlap
(Klie et al., 2024, §3.3.3).

## Reference labels

For example, Çelebi and Penczynski (2026, [§4](llm_evaluation.md#sources)) evaluated a model only on items
where two annotators agreed. How does the denominator change if a majority suffices?

In this constructed example three annotators label two items. A program predicts A for both.

| Item | Votes | Unanimous label | Majority label |
|---|---|---|---|
| 1 | A, A, A | A | A |
| 2 | A, B, B | None | B |

Scoring only unanimous items gives the program 1/1 correct. Scoring items with a majority gives it 1/2.
The two rules agree on the label for the only item they share. See also
[accuracy at successive steps](llm_evaluation.md#worked-example).

## Adjudication

Describe how the final label was chosen, including who broke ties (Klie et al., 2024, §6, Reporting
and Adjudication). In 46% of the labelling datasets reviewed, the procedure was unclear or missing
(Klie et al., 2024, §5.7). Keep the individual labels as well as the final ones for error analysis
(Klie et al., 2024, §6, Adjudication).

To estimate the error rate after adjudication, have experts check a random sample of the final labels
(Klie et al., 2024, §§5.8 and 6). Choose the sample size for the desired precision and confidence level
(Klie et al., 2024, §6, Error rate analysis). For automated labels, see
[sensitivity to task design](llm_evaluation.md#sensitivity-to-task-design).

### With project tools

The agreement example compares each simulated coder with a rule that marks only the first word of each
utterance as accented.

## Samples from long recordings

For the amount of speech over a day, take clips at random (Casillas & Cristia, 2019, §5.2).
Selecting the clips with the most speech targets peak activity (Casillas & Cristia, 2019, §5.2).
To budget the work, time a few clips from different parts of the sample (Casillas & Cristia, 2019, §5.4).
Segmenting speech and identifying speakers can take 4 to 20 minutes per minute of audio, depending on
the precision needed and how many people talk (Casillas & Cristia, 2019, §5.4).

Check [automatic counts](automatic_coding.md) against human annotation when working with a new population
(Casillas & Cristia, 2019, §§3.3.1 and 5). In their review, correlations between LENA and human counts
exceeded .6 for adult words but averaged below .3 across three reports for conversational turns
(Casillas & Cristia, 2019, §4.2.2).

## Sources

- Casillas, M., & Cristia, A. (2019). A step-by-step guide to collecting and analyzing long-format
  speech environment (LFSE) recordings. Collabra: Psychology, 5(1), 24.
  [doi:10.1525/collabra.209](https://doi.org/10.1525/collabra.209)
- Klie, J.-C., Eckart de Castilho, R., & Gurevych, I. (2024). Analyzing dataset annotation quality management in the
  wild. Computational Linguistics, 50(3), 817–866.
  [doi:10.1162/coli_a_00516](https://doi.org/10.1162/coli_a_00516).
