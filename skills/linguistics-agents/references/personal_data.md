# Handling personal data

Check first [what counts as personal data](privacy.md#what-counts-as-personal-data).

## How projects handle personal data

- Keep personal data outside the agent session. The researcher runs the analysis locally and checks
  the output for identifying information before sharing it. If the agent must have no access, work in a
  separate environment without the real files. A folder name, read-only permissions and Git ignore rules
  cannot enforce that separation.
- Give the agent invented rows with the same column types. For example, ask it to count decimal commas by
  lab. Check the script for file writes and network requests before running it. Review warnings, error messages
  and small groups as well as the requested counts. Share only what the study permits.
- Plan how to protect identities before collecting data (Hart et al., 2016, rule 8).
- Replace direct identifiers with project codes and keep the key separately (Hart et al., 2016, rule 8).
  Treat the coded data as [personal data](privacy.md#what-counts-as-personal-data).
- Send a language model only the data the task requires (Törnberg, 2024, §8, point 5).
  Examples of fields to omit when unnecessary include names,
  contact details, platform IDs, exact dates and free text that is not analysed.

### With project tools

Set `personal_data` in `tools/config.json` to match the raw data. Active hooks flag common attempts to read personal
raw files. For example, the hook can block `head data/raw/export.csv` and allow `Rscript analysis/inspect.R`. The
latter command tells the hook nothing about what R will read or print. Shell checks cover common commands. A computed
path can escape detection and an unfamiliar option can cause a refusal. Review the command before retrying.

- `check_project.R` flags CSV and TSV headers such as `email` and `prolific_id`. It does not check the
  values. It flags recognised binary tables, including Excel and Parquet files, because it cannot inspect
  their contents. It also flags recordings when `personal_data` is true. Other formats can pass unchecked.
- Only the researcher can approve a file for sharing. After checking the contents, including hidden sheets
  and metadata, they can add its exact path to `"reviewed"` in `tools/config.json`. A pattern also covers
  future matches. Check the file again after changes. The hooks flag direct changes to `tools/`.
- A table that has to keep a personal column describes it with `display: restricted` in `data/data-dict.yaml`
  ([data dictionary](data_dictionary.md)).

## Sources

- [Hart et al. (2016)](data.md#sources) on keeping the key apart and testing whether people can be identified.
- [Törnberg (2024)](llms.md#sources) on sending only the data that are needed to a language model.
