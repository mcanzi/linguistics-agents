# Transparency about AI use

This skill records coding assistance in `ai_usage.csv`, one row per session, and analytic
decisions in [`decisions.md`](project.md#decisionsmd).

When the model supplies [annotations](llms.md), record its version
([Törnberg, 2024, §2](llms.md#sources)), the exact prompts
([Törnberg, 2024, §4](llms.md#sources)) and the settings
([Törnberg, 2024, §7](llms.md#sources)).
The provider may withdraw that version
([Çelebi & Penczynski, 2026, §7.3](llm_evaluation.md#sources)).

## The log

The session log has fields for date, tool, tool version, model, skill version, session ID and purpose.
Leave unknown optional fields empty. Name the task precisely, for example “plotting code for figure 2”.
Check the record with the researcher.

### With project tools

Hermes Agent records the session on the first turn and reminds the agent about the purpose before
each turn. It has no reminder at the end. The other hooks log at startup and add the tool version
and models when available. Check the row manually if a warning identifies an invalid transcript
entry or extension list. If Git reports changes outside the log and the purpose is missing,
the stop hook asks the agent to record it.

Log updates run one at a time. If an update times out, check whether another session is writing the log. Remove an
abandoned `.ai_usage.csv.lock` folder only after all writers have stopped.

```sh
Rscript --vanilla tools/run.R ai_log purpose "fitting the duration models" --session ID
Rscript --vanilla tools/run.R ai_log add --tool "Claude.ai" --model "Claude Opus 5.5" --purpose "explaining a convergence warning"
Rscript --vanilla tools/run.R ai_log disclosure
```

`purpose` without `--session` fills in the latest row. If two agents used the same ID, add
`--tool` with the name from the log, for example `--session ID --tool "Hermes Agent"`.
For sessions the hooks missed,
`add` requires `--tool`, `--model` and `--purpose`. It defaults to today’s date, so supply
`--date YYYY-MM-DD` for an earlier session. Include `--tool-version` when known.
`disclosure` prints one sentence for each
tool, version and set of models, with the days and the purposes.

For multiline text on Windows, run `file.path(R.home("bin"), "Rscript.exe")` in R and
replace `Rscript` in the commands above with the path it prints.

## Disclosure statements

Check the venue’s current policy before drafting a statement.

- The [ACL publication ethics policy](#sources) makes authors responsible for the submission
  and excludes AI tools from authorship. Under “Guidelines for Generative Assistance in
  Authorship”, disclose generated content in the Acknowledgements. Proofreading alone
  is exempt (point a).
- The [ACL 2023 policy](#sources) asked authors to describe what coding assistants
  contributed, for example in the README accompanying the code.
- Springer Nature’s [manuscript policy](#sources) excludes AI authorship and requires
  verifiable source material for generated visuals. For published visuals made with AI,
  identify the system, purpose and extent of its use in the declaration and specify the
  assistance in the caption or legend (“Transparency and disclosure for visual content”).

Draft from the actual log and ask the researcher to check the statement.
This constructed example assumes the authors verified the code.

> We used Claude Code 2.1 with Claude Opus 5.5 to draft the R script that combines participant and trial
> tables. We checked the resulting rows against the original files and take responsibility
> for the code.

## Transcripts

A local transcript can include command output
([Claude Code documentation](https://code.claude.com/docs/en/how-claude-code-works)).
This skill treats transcripts as private. See [personal data](personal_data.md).

### Transcript folders

By default, [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) writes sessions
under `~/.claude/projects/` and [Codex](https://learn.chatgpt.com/docs/reference/troubleshooting)
under `~/.codex/sessions/`. For Posit Assistant, `ai_log.R` looks for messages under
`~/.posit/assistant/workspaces/`. Pi and Hermes Agent pass the session ID and model name
directly. Neither adapter sends conversation text to the log.

The [Claude Code settings reference](https://code.claude.com/docs/en/settings-reference)
gives a default of 30 days for `cleanupPeriodDays`. Sessions started or last continued
in Claude Desktop or Cowork have separate retention rules.

## What the agent says about its own work

In the final report, identify any skipped steps, checks that could not run and answers
based on memory alone.

## Sources

- Association for Computational Linguistics. ACL policy on publication ethics.
  <https://www.aclweb.org/adminwiki/index.php/ACL_Policy_on_Publication_Ethics>
- Association for Computational Linguistics (2023). ACL 2023 policy on AI writing assistance.
  <https://2023.aclweb.org/blog/ACL-2023-policy/>
- Springer Nature. AI use in manuscript preparation.
  <https://www.springernature.com/gp/policies/editorial-policies/ai-manuscript-preparation>
- [Çelebi & Penczynski (2026)](llm_evaluation.md#sources)
- [Törnberg (2024)](llms.md#sources) on reporting models, versions and settings.
