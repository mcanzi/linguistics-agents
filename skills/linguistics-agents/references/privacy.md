# Personal data

## What the model provider sees

Treat files, command output and tables that a cloud agent reads as potentially visible to the model provider. What the
provider may keep or use depends on the plan and its terms, which the researcher's institution may have checked already.
If consent or ethics approval requires data to stay on the researcher's computer, keep them out of the agent's view.

Apply the same checks to online transcription, forced alignment and translation services.
Some archives forbid uploads to these services. PARADISEC requires an assurance that the service will not
retain the data.

## What counts as personal data

Under the GDPR, personal data are any information relating to an identified or identifiable person. A person is
identifiable when someone could identify them by any means reasonably likely to be used. Linguistic studies can contain
several forms of personal data.

- Voice and video recordings can identify speakers.
- Transcripts and free text answers often name people, places and events.
- Recruitment platforms issue participant IDs, such as Prolific IDs.
- Check names, contact details, IP addresses, dates of birth and session dates and locations.
- Age, village, occupation and family details together may identify someone in a small community.

Pseudonymised data, where the link to the person is kept separately, are still personal data. Prolific, for
example, gives researchers pseudonymised Prolific IDs, and Prolific can link each ID to a person. Only data that can
no longer be linked to anyone by reasonable means are anonymous.

Some data are special categories with stricter rules. Examples include health data (aphasia, stuttering, hearing loss,
dementia), data revealing ethnic origin, religion or political opinions, and biometric data used to identify a person,
such as a voiceprint made from a recording for speaker identification. Scientific research can process them with
safeguards such as pseudonymisation and data minimisation, under the law of the country and the ethics approval.

Outside the EU other laws apply. In every case the consent form and the ethics approval set the limits.

## How projects handle personal data

- Keep personal data outside the agent session. The researcher runs the analysis locally and checks
  the output for identifying information before sharing it. If the agent must have no access, work in a
  separate environment without the real files. A folder name, read-only permissions and Git ignore rules
  cannot enforce that separation.
- Give the agent invented rows with the same column types. For example, ask it to count decimal commas by
  lab. Check the script for file writes and network requests before running it. Review warnings, error messages
  and small groups as well as the requested counts. Share only what the study permits.
- The first script replaces every identifier with a project code (`P01`). The key that links codes to people stays
  outside Git, where the ethics approval says.
- Derived data keep only what the analysis needs. Drop names, contact details, platform IDs, exact dates and free
  text that is not analysed.

### With project tools

Set `personal_data` in `tools/config.json` to match the raw data. Active hooks flag common attempts
to read personal raw files. For example, the hook can block `head data/raw/export.csv` and allow
`Rscript analysis/inspect.R`. The latter command tells the hook nothing about what R will read or print.
Shell checks cover common commands. A computed path can escape detection and an unfamiliar option can
cause a refusal. Review the command before retrying.

- `check_project.py` flags CSV and TSV headers such as `email` and `prolific_id`. It does not check the
  values. It flags recognised binary tables, including Excel and Parquet files, because it cannot inspect
  their contents. It also flags recordings when `personal_data` is true. Other formats can pass unchecked.
- Only the researcher can approve a file for sharing. After checking the contents, including hidden sheets
  and metadata, they can add its exact path to `"reviewed"` in `tools/config.json`. A pattern also covers
  future matches. Check the file again after changes. The hooks flag direct changes to `tools/`.
- A table that has to keep a personal column describes it with `display: restricted` in `data/data-dict.yaml`
  ([data.md](data.md)).

## Recordings and transcripts

A voice can identify the speaker even after someone removes names from the transcript.
Data can be shared only when the participants agreed, so the consent form asks for it before anything is
recorded (Bochynska et al. 2023). Recordings are shared only as the consent form allows, often through an archive
with access conditions
([fieldwork.md](fieldwork.md)). Transcripts are anonymised by a person who reads them, with a list of what was
replaced. An agent may help only when the transcripts may be sent to its provider.

## Recruitment platforms

Prolific asks researchers not to collect personally identifiable information without its written approval, not to
try to identify participants, and to contact them only through Prolific. Researchers remain responsible for data
protection. Replace Prolific IDs with project codes in the first script, and keep the raw export in `data/raw/`.

## Local models

Posit Assistant can use local models through Ollama or LM Studio. Check whether the whole workflow stays on
the computer, including any external tools. Review the model's output before using it.

## Sources

- Bochynska, A., Keeble, L., Halfacre, C., Casillas, J. V., Champagne, I.-A., Chen, K., Röthlisberger, M.,
  Buchanan, E. M., & Roettger, T. B. (2023). Reproducible research practices and transparency across linguistics.
  Glossa Psycholinguistics, 2(1), 18. <https://doi.org/10.5070/G6011239>

## Legal and platform documentation

- Regulation (EU) 2016/679 (General Data Protection Regulation), Article 4 (definitions), Article 9 (special
  categories), Article 89 (safeguards for research) and Recital 26. <https://gdpr-info.eu/>
- Prolific researcher help. Participant verification and identifiers; Can I ask participants for their personal
  information? <https://researcher-help.prolific.com/>
- PARADISEC. Access conditions. <https://www.paradisec.org.au/deposit/access-conditions/>
