# Corpus design

Use this guide to compile a corpus, to select part of an existing one, or to judge whether a corpus supports a
conclusion. Searching and counting are covered in [corpus studies](corpora.md).

## Population

Before deciding how large a corpus to build, define which texts or speakers belong to the population
and which categories the sample should cover (Biber, 1993, §1).

- Define registers by the situation, including the channel, setting, audience and purpose
  (Biber, 1993, Table 1). Grouping texts by their linguistic features requires a corpus to analyse
  (Biber, 1993, §2).
- Identify the sampling frame, the list from which to draw the sample (Biber, 1993, §1).
  For published books, a national bibliography may allow random sampling within categories
  (Biber, 1993, §1). For spontaneous conversation, where no such list exists, one option is to
  sample settings such as homes and workplaces (Biber, 1993, Table 2).

## Proportions

To estimate what people typically produce or encounter, sample people and record what they say
and write or what they hear and read (Biber, 1993, §3.1). To describe variation across registers,
include uncommon registers even if they account for little of the average person's language use
(Biber, 1993, §3.1).

## Size

In technical prose, the first
200 words of ten texts yielded about 740 different words, compared with about 570 on average in
2,000 consecutive words from one text (Biber, 1993, Figure 6).

Rare features may need longer extracts (Biber, 1993, §4.1). For example, the reliability of counts
of conditional clauses across extracts of 1,000 words was .31 in the written LOB corpus and .79
in the spoken London–Lund corpus (Biber, 1993, §4.1).

To estimate a mean rate across texts, choose the margin of error and estimate the standard deviation
of the rates from a pilot sample (Biber, 1993, §4.2.2). For a simple random sample, this calculation
uses a normal approximation to a 95% interval with a margin of 5% of the mean
(Biber, 1993, §3.2 and equation 4.3).

```r
texts_needed <- function(mean, sd, precision = 0.05) ceiling((1.96 * sd / (precision * mean))^2)
```

Using rates per 1,000 words from 481 English texts across 23 registers, Biber (1993, Table 4)
estimated that nouns would need 60 texts and conditional clauses 1,190. Halving the margin quadruples
the sample size before rounding (Biber, 1993, §3.2).

- For several features, plan for the one with the largest standard deviation relative to its mean
  (Biber, 1993, §4.2.2).
- One way to allocate texts across registers is to set a minimum for each and give more of the
  remaining texts to registers with greater internal variation (Biber, 1993, §4.2.3).
- Analyse the pilot corpus and revise the design before collecting more texts (Biber, 1993, §5).

For [related observations](related_observations.md) and [power for group comparisons](power.md),
see the separate guides.

## Speakers and writers

Include available demographic information about speakers in the analysis of a register
(Smith & Waters, 2019, §6). Even after sampling at random, check which groups the sample covers
in each period (Smith & Waters, 2019, §3.2.2).

In three periods of the radio programme Desert Island Discs, the random samples of 20 guests
included 8, 12 and 3 people under 50 (Smith & Waters, 2019, Table 3). The authors also selected
20 guests per period by age, gender, education and occupation, with 10 under 50 in each period
(Smith & Waters, 2019, Table 2). The random sample included too few guests in the lower education
and occupation groups to compare their use of adverbs ending in ‘ly’ with that of the other groups
(Smith & Waters, 2019, §4.2, Table 8).

## Reporting

Hashimoto and Nelson (2024, §3.2) counted 709 uses of corpora in 370 articles. They counted a corpus twice
if two articles used it (Hashimoto & Nelson, 2024, §3.2). The descriptions omitted the sampling
method in 409 cases (§4.2) and the number of texts in 407 (§4.5).

- Describe the population and explain why the corpus suits the question, even for a familiar corpus
  (Hashimoto & Nelson, 2024, §5.1). Cite its [documentation](data_citation.md) where available
  (Hashimoto & Nelson, 2024, §5.1).
- Give the number of texts and word tokens and the years of production (Hashimoto & Nelson, 2024, Table 2).
- Describe how the sample was drawn (Hashimoto & Nelson, 2024, Table 2).
- Specify the mode, such as speech, writing or signing, and the relevant dialects, registers or genres
  (Hashimoto & Nelson, 2024, Table 2).

## Sources

- Hashimoto, B., & Nelson, K. (2024). Recent trends in corpus design and reporting: A methodological synthesis. Research
  in Corpus Linguistics, 12(1), 59–88. [doi:10.32714/ricl.12.01.03](https://doi.org/10.32714/ricl.12.01.03).
- Biber, D. (1993). Representativeness in corpus design. Literary and Linguistic Computing, 8(4), 243–257.
  [doi:10.1093/llc/8.4.243](https://doi.org/10.1093/llc/8.4.243)
- Smith, N., & Waters, C. (2019). Variation and change in a specialized register: A comparison of random and
  sociolinguistic sampling outcomes in Desert Island Discs. International Journal of Corpus Linguistics, 24(2),
  169–201. [doi:10.1075/ijcl.17117.smi](https://doi.org/10.1075/ijcl.17117.smi). Read as the
  [author manuscript](https://hdl.handle.net/2381/44784).
