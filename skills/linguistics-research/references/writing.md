# Papers

Keep the researcher's voice and meaning. Draft or edit only what they ask for and show each change.

## Numbers and results

Generate every result with inline code in Quarto or import tables and values from the analysis
([reproducibility.md](reproducibility.md)). A claim about the results is checked against the output of the final models
before it goes into the text.

For a rendered Markdown or plain text manuscript, add a `claims` object to `study.json`. Each entry names
two result IDs, one for the paper and one for a CSV table. For example, the
[experiment](../assets/examples/experiment/study.json) checks the number of excluded trials.

```json
{
  "training": {
    "paper": "paper",
    "result": "removed",
    "where": {"rule": "training"},
    "text": "excluded {observations} trials."
  }
}
```

In `where`, give column names and exact text values that select one row. Use `{}` for a table with one row.
In `text`, surround numeric fields with enough of the passage to identify it once. Use `{observations}` for
the value as written in the CSV or `{estimate:.2f}` for two decimal places. A passage can use several fields,
for example `Duration was {estimate:.2f} ms (95% CI [{lower:.2f}, {upper:.2f}]).` Save converted units and
percentages in the table before linking them.

`check` compares the saved files. `reproduce` also compares the rebuilt files, even when the CSV has a
tolerance. Spaces and line breaks count as one space. Check unlinked numbers, the interpretation of the
results and the final typeset copy by hand. Review the links themselves when the manuscript changes.

## References

Check each reference against its DOI or publisher's page. Verify quotations against the source itself.
A model can invent references or confuse authors, years and titles. Fetch the BibTeX entry for a DOI with
a command like this one.

```sh
curl -LH "Accept: application/x-bibtex" https://doi.org/10.5334/joc.10
```

`python3 tools/references.py` asks doi.org for the record of each DOI in the `.bib` files of `paper/`, or in the
BibTeX and CSL JSON files it is given. It reports DOIs that are not registered, titles and years that differ from
the record, DOIs it could not check and entries without a DOI. Only the DOIs leave the computer. Authors, pages
and quotations still need the source itself.

Compare the entry with the publisher's page, since the metadata can be incomplete. A source the agent could not
open is marked as unchecked, and the researcher decides about it. For data citations follow
[data.md](data.md). Cite R packages with `citation("lme4")`.

## Glossed examples

Interlinear glosses follow the Leipzig Glossing Rules.

1. Align the left edge of each gloss with the corresponding word.
2. Separate morphemes with matching hyphens in the example and gloss. Use an equals sign for clitics.
3. Grammatical morphemes are glossed with category labels in capitals, usually small capitals (`PST`, `PL`).
4. One element glossed by several labels or words separates them with periods (`come.out-INF`).
5. Person and number are written together without a period (`1PL`).
6. A gloss for an element that is not overt goes in square brackets (`boy[NOM.SG]`), or the example gets `Ø`.
7. Inherent categories such as gender go in round brackets (`tree(G4)`).
8. A bipartite element repeats its gloss or uses a label such as `STEM`.
9. Infixes and their glosses go in angle brackets (`b<um>ili`, `<ACTFOC>buy`).
10. Reduplication is joined with a tilde (`bi~bili`, `IPFV~buy`).

An example has the language and its source, the example line, the gloss line and a translation in quotes.

```
(1) Lezgian (Haspelmath 1993: 207)
    Gila abur-u-n     ferma hamišaluǧ güǧüna amuq'-da-č.
    now  they-OBL-GEN farm  forever   behind stay-FUT-NEG
    'Now their farm will not stay behind forever.'
```

Glosses are part of the analysis, so an author may change the gloss of a cited example. In LaTeX, packages such as
`gb4e` and `expex` align glosses. In Word or Quarto output for Word, use a table without borders. Examples from a
corpus or archive also cite the data ([data.md](data.md)), and examples from introspection, the author's own or
someone else's, say so (Berez-Kroeker et al. 2018).

## Statement on AI use

Every paper written with AI tools says so, in the form the venue asks for ([transparency.md](transparency.md)).

## Sources

- Berez-Kroeker, A. L., Gawne, L., Kung, S. S., Kelly, B. F., Heston, T., Holton, G., Pulsifer, P., Beaver, D. I.,
  Chelliah, S., Dubinsky, S., Meier, R. P., Thieberger, N., Rice, K., & Woodbury, A. C. (2018). Reproducible
  research in linguistics: A position statement on data citation and attribution in our field. *Linguistics*,
  56(1), 1–18. <https://doi.org/10.1515/ling-2017-0032>
- Comrie, B., Haspelmath, M., & Bickel, B. (2015). *The Leipzig Glossing Rules. Conventions for interlinear
  morpheme-by-morpheme glosses* (last change 31 May 2015). Max Planck Institute for Evolutionary Anthropology.
  <https://www.eva.mpg.de/lingua/pdf/Glossing-Rules.pdf>
