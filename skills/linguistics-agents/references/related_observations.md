# Related observations

Observations from the same participant can be related (Winter & Grice, 2021, §1).
In Winter and Grice’s example, 28 observations come from four people (2021, Figure 1).
Allowing the intercept and slope to vary across those people widens the 95% credible interval
for the slope (Winter & Grice, 2021, §2).

## Finding the groups

Decide which populations the result should describe (Winter & Grice, 2021, §4).
For a comparison of specific dialects, dialect can be a fixed effect (Winter & Grice, 2021, note 4).
To generalise across dialects, the authors recommend a random effect for dialect
(Winter & Grice, 2021, note 4).

| Data | Source of dependence | One way to account for it | Source |
|---|---|---|---|
| Speech perception | The voice that recorded the stimuli | Sample several voices and fit a random effect for voice | Winter & Grice, 2021, §3.5 |
| Dialogue | The same two people interact repeatedly | Fit a random effect for the pair | Winter & Grice, 2021, §3.6 |
| Speech perception | A listener hears the same talker several times | Fit a random effect for the listener and talker combination | Winter & Grice, 2021, §3.6 |
| Active and passive clauses | Speakers, verbs and registers recur | Model all three sources of variation together | Winter & Grice, 2021, §3.8 |
| Dialect survey | Speakers share a location | Fit a random effect for location | Winter & Grice, 2021, §3.2 |
| Repeated trials | Performance changes during the task | Model a [smooth over trial order](gamms.md) | Winter & Grice, 2021, §3.4 |

When a corpus lacks author identifiers, paragraph or chapter boundaries can still identify clusters
of observations within texts (Winter & Grice, 2021, §3.8). For sampling see [corpus design](corpus_design.md).
For geographic and genealogical dependence see [related languages](related_languages.md).

Give every speaker, item or text its own code. If each village has a speaker 1, a random effect for speaker treats
them all as the same person (Harrison et al., 2018, “Choosing random effects I: crossed or nested?”).

### Few groups

With fewer than five speakers, items or villages, a [mixed model](mixed_models.md#random-effects) may estimate the
variance between them as zero or far from its true value (Harrison et al., 2018, “Considerations when fitting random
effects”). An estimate of zero makes the model equivalent to one without the random effect
(Harrison et al., 2018, “Considerations when fitting random effects”).
Estimates from a fixed effect for the group apply only to the groups observed
(Harrison et al., 2018, “Making predictions for unmeasured groups”).

## Exact repetitions

An exact repetition is another production of the same item by the same speaker in the same linguistic
context (Winter & Grice, 2021, §3.7). Repetition can shorten a word, so averaging over repetitions
can mix a systematic change with variation around a target (Winter & Grice, 2021, §3.7).
Unless repetition itself is of interest, consider adding speakers and items before asking for
more repetitions (Winter & Grice, 2021, §3.7). Extra trials from a few participants are of limited
help when small effects vary substantially between people
([Vasishth & Gelman, 2021, §4.3](effect_sizes.md#sources)).

## Reporting

If one talker recorded all the stimuli, limit conclusions about voices to that talker
(Winter & Grice, 2021, §3.5). For a [corpus sample](corpora.md#rates-per-speaker), a pooled difference
can come from one speaker (Winter & Grice, 2021, Table 1). In the authors’ constructed example, five
speakers each produce ten active and ten passive clauses, and one produces 40 active and ten passive
clauses (Winter & Grice, 2021, Table 1). Together they produce 90 active and 60 passive clauses.

## Sources

- Winter, B., & Grice, M. (2021). Independence and generalizability in linguistics. Linguistics, 59(5), 1251–1277.
  [doi:10.1515/ling-2019-0049](https://doi.org/10.1515/ling-2019-0049)
- Harrison, X. A., Donaldson, L., Correa-Cano, M. E., Evans, J., Fisher, D. N., Goodwin, C. E. D., Robinson, B. S.,
  Hodgson, D. J., & Inger, R. (2018). A brief introduction to mixed effects modelling and multi-model inference in
  ecology. PeerJ, 6, e4794. [doi:10.7717/peerj.4794](https://doi.org/10.7717/peerj.4794).
- [Vasishth & Gelman (2021)](effect_sizes.md#sources) on repeated observations from small samples.
