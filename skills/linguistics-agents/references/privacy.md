# Personal data

For project rules on what an agent may see, consult [handling personal data](personal_data.md).

## What the model provider sees

In Positron, prompts and responses can go to the selected provider, whose terms govern
retention ([Posit, Privacy and terms](https://positron.posit.co/assistant-provider-info.html)).
[Posit Assistant](https://positron.posit.co/assistant-providers.html) also supports local
models through Ollama and LM Studio.

For text annotation with a language model, Törnberg (2024, §8, point 1) recommends
obtaining explicit consent for that use of personal data. Send only the data the task
requires ([Törnberg, 2024, §8, point 5](llms.md#sources)).

[PARADISEC’s access conditions](https://www.paradisec.org.au/deposit/access-conditions/)
require an assurance that web services will not retain uploaded data. For OpenAI,
Rev-AI and similar services, PARADISEC requires an API that explicitly allows processing
without storage (Conditions of access, paragraph 3). Each item also has its own restrictions
(Conditions of access, paragraph 1).

## What counts as personal data

Under the [GDPR](https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/pdf), personal data
relate to an identified or identifiable person (Article 4(1)). Consider the means
reasonably likely to be used to identify someone, including by other people (Recital 26).
Coded data remain personal for a researcher who can link them to people with a separate
key (Article 4(5) and Recital 26).

Processing personal data requires a lawful basis (Article 6(1)). Special categories
include health data, ethnic origin and biometric data used to identify a person uniquely
(Article 9(1)). Processing such data also requires an exception under Article 9(2).
The research exception requires necessity, a basis in EU or member state law and
specific safeguards (Article 9(2)(j)). Research safeguards must ensure data minimisation
and can include pseudonymisation (Article 89(1)).

## Recordings and transcripts

Speech and video can identify participants (Bochynska et al., 2023, §4.1.3).
Combinations of demographic details can do the same in a survey (Bochynska et al.,
2023, §4.1.3). See also [identifying details in quotations](qualitative.md#confidentiality).

- Ask about data sharing when obtaining consent (Bochynska et al., 2023, Table 3).
- A daylong recording may capture bystanders who have not agreed to take part
  ([Casillas & Cristia, 2019, §3.2.1](annotation.md#sources)).
- Plan long-term storage before collecting recordings (Casillas & Cristia, 2019, §3.2.2).
- Give participants a way to pause the recording and request deletion of clips
  (Casillas & Cristia, 2019, §3.2.1).
- Before public release, ask an authorised colleague to check whether the data still
  identify anyone ([Hart et al., 2016, rule 8](data.md#sources)).
- If the data cannot be shared, explain why and share the metadata where permitted
  (Bochynska et al., 2023, §4.1.3). See [language archives](archiving.md#language-archives).

The CARE principles for Indigenous data cover collective benefit, authority to control,
responsibility and ethics (Carroll et al., 2020, Figure 2). Indigenous Peoples determine
how their data are governed and assess the risks and benefits of further uses under
these principles (Carroll et al., 2020, p. 6).

## Recruitment platforms

Prolific provides [pseudonymised participant information](https://researcher-help.prolific.com/en/articles/445116-participants-personal-data)
and prohibits attempts to identify participants (Prolific, “How should I handle participants’ personal data?”).
Collecting direct identifiers requires [prior written approval from Prolific](https://researcher-help.prolific.com/en/articles/445117-can-i-ask-participants-for-their-personal-information-identifiers).
Use [Prolific messages or its email relay](https://researcher-help.prolific.com/en/articles/445235-how-can-i-contact-participants)
to contact participants.

## Sources

- [Casillas & Cristia (2019)](annotation.md#sources) on recordings of the whole day.
- Bochynska, A., Keeble, L., Halfacre, C., Casillas, J. V., Champagne, I.-A., Chen, K., Röthlisberger, M.,
  Buchanan, E. M., & Roettger, T. B. (2023). Reproducible research practices and transparency across linguistics.
  Glossa Psycholinguistics, 2(1), 18. <https://doi.org/10.5070/G6011239>
- Carroll, S. R., Garba, I., Figueroa-Rodríguez, O. L., Holbrook, J., Lovett, R., Materechera, S., Parsons, M.,
  Raseroka, K., Rodriguez-Lonebear, D., Rowe, R., Sara, R., Walker, J. D., Anderson, J., & Hudson, M. (2020). The
  CARE principles for Indigenous data governance. Data Science Journal, 19, 43. <https://doi.org/10.5334/dsj-2020-043>
- [Hart et al. (2016)](data.md#sources) on checking for identifying information.
- [Törnberg (2024)](llms.md#sources) on consent and data protection when texts go to a model.
