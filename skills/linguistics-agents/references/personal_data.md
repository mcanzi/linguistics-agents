# Handling personal data

Check first [what counts as personal data](privacy.md#what-counts-as-personal-data).

## How projects handle personal data

Keep personal data outside the agent session by default. For cloud models or when the destination is
uncertain, the researcher runs the analysis privately and checks the output before sharing it. If the agent
must have no access, work in a separate environment without the real files. A folder name, read-only
permissions and Git ignore rules cannot enforce that separation.

A researcher may approve access for one session if the study permits it and the model runs on the
researcher’s computer. The computer can stay online. Use only the files and fields needed for the task.

Confirm where the model runs. A local server can forward requests to a remote service. Check which
models handle retries, summaries and delegated work. Tools, extensions and shared memory may transmit
data independently. Saved conversations can contain records, including tool
output. Never share them or resume them with a remote model. Review derived files, logs and temporary
output before giving another agent access to the project.

## Limiting access

- When direct access is unavailable, give the agent invented rows with the same column types. For example,
  ask it to count decimal commas by lab. Check the script for file writes and network requests before
  running it. Review warnings, error messages and small groups as well as the requested counts.
  Share only what the study permits.
- Plan how to protect identities before collecting data (Hart et al., 2016, rule 8).
- Replace direct identifiers with project codes and keep the key separately (Hart et al., 2016, rule 8).
  Treat the coded data as [personal data](privacy.md#what-counts-as-personal-data).
- Send a language model only the data the task requires (Törnberg, 2024, §8, point 5).
  Examples of fields to omit when unnecessary include names,
  contact details, platform IDs, exact dates and free text that is not analysed.

### With project tools

Keep `personal_data` set to `true` for personal data, including local analysis. Only the Pi extension can
grant the exception. Follow [the Pi instructions](setup.md#local-analysis-with-pi) and wait for confirmation
in the startup message. Hermes Agent keeps the restrictions even for a local model. A summary or
fallback request can reach another provider outside the plugin’s control.
A request in chat cannot grant access. Commit and archive checks still apply.

Outside an approved session, active hooks flag common attempts to read personal
raw files. For example, the hook can block `head data/raw/export.csv` and allow `Rscript analysis/inspect.R`. The
latter command tells the hook nothing about what R will read or print. In inline R code the hook checks
common paths built with `file.path()`, `here()` and `paste0()` without running the code. More complex paths
can escape detection. Check that Git ignores the raw folder and limit searches to the folders you need.

- `check_project.R` flags CSV and TSV headers such as `email` and `prolific_id`. It checks both possible
  readings when a CSV header mixes commas and semicolons. It does not check the values.
  It flags recognised binary tables, including Excel and Parquet files, because it cannot inspect
  their contents. It also flags recordings when `personal_data` is true. Other formats can pass unchecked.
- Only the researcher can approve a file for sharing. After checking the contents, including hidden sheets
  and metadata, they can add its exact path to `"reviewed"` in `tools/config.json`. A pattern also covers
  future matches. Check the file again after changes. The hooks flag direct changes to `tools/`.
- A table that has to keep a personal column describes it with `display: restricted` in `data/data-dict.yaml`
  ([data dictionary](data_dictionary.md)).

## Sources

- [Hart et al. (2016)](data.md#sources) on keeping the key apart and testing whether people can be identified.
- [Törnberg (2024)](llms.md#sources) on sending only the data that are needed to a language model.
