# Transparency about AI use

Readers, reviewers and journals ask which AI tools were used, in which versions, and for what. Each project keeps
the answer in `ai_usage.csv`, one row per session, and its analytic decisions in `decisions.md`.

When AI outputs are observations or stimuli, follow [llms.md](llms.md) as well. A session summary alone cannot
reconstruct a set of annotations.

## The log

| Column | Holds | Filled in by |
|---|---|---|
| `date` | the day the session started | the hook, or by hand for a chat |
| `tool` | Claude Code, Codex, Posit Assistant, or a chat such as Claude.ai | the hook, or by hand |
| `tool_version` | the version of the tool | the hook, from the session's transcript |
| `model` | the models the session used, separated by `; ` | the hook, from its input and the transcript |
| `skill_version` | the version of this skill | the hook |
| `session` | the tool's id for the session | the hook |
| `purpose` | a few words on what the session was for | the agent, in words the researcher agrees with |

The hooks add the row when a session starts and fill in the version and models when it ends. If a transcript
entry or the Positron extension list cannot be parsed, check the warning and verify the row manually. When files changed
and the purpose is still empty, the hook asks the agent once to record it.

```sh
python3 tools/ai_log.py purpose "fitting the duration models" --session ID
python3 tools/ai_log.py add --tool "Claude.ai" --model "Claude Opus 5.5" --purpose "explaining a convergence warning"
python3 tools/ai_log.py disclosure
```

`purpose` without `--session` fills in the latest row. `add` records a session that no hook logged, such as a chat
in the browser, with `--date` and `--tool-version` when they are known. `disclosure` prints one sentence for each
tool, version and set of models, with the days and the purposes.

Name the task, such as “data cleaning code”, “plotting code for figure 2”, “explaining a convergence warning”
or “editing the methods section”. A reader should be able to tell which part of the study the agent assisted with.

## Disclosure statements

Journals and conferences set their own rules, and the rules change, so read the current policy of the venue before
drafting a statement. The policies below illustrate how requirements differ.

- ACL does not accept generative AI tools as authors and holds the authors responsible for all content. Spelling and
  grammar checks and a few other uses the policy lists need no statement, and the rest are disclosed in the
  Acknowledgements. Its 2023 policy asks authors to acknowledge coding assistants and the scope of their use, for
  example in the README.
- Springer Nature does not accept AI systems as authors. Its AI declaration gives the system used, the purpose of
  its use and the extent of its contribution. AI-generated images are allowed only when their inputs and source
  material can be verified.

Draft the statement from `python3 tools/ai_log.py disclosure`, and let the researcher edit it. It names the tools,
their versions and models, what they were used for, and that the authors checked the output and are responsible for
it. Adapt the following example to the actual record.

> We used Claude Code 2.1 with Claude Opus 5.5 between March and May 2026 to write and debug the R code for data
> cleaning and the mixed models, and Claude.ai with Claude Opus 5.5 to edit the language of the methods section.
> The authors checked all code and text and take full responsibility for them. The sessions are listed in
> `ai_usage.csv` in the repository.

## Transcripts

Claude Code stores local transcripts in `~/.claude/projects/`, Codex in `~/.codex/sessions/` and Posit Assistant in
`~/.posit/assistant/workspaces/`. Transcripts may include personal data from files or command output. They stay private
unless the researcher decides otherwise. Claude Code deletes transcripts after 30 days by default. A researcher who
wants to keep them sets `cleanupPeriodDays` in `~/.claude/settings.json` to a larger number.

## What the agent says about its own work

Tell the researcher what could not be run or checked, when an answer rests on memory and not on documentation or
output, and when a step was skipped. Write it in the final report of the session, and in the code where it applies.

## Sources

- Association for Computational Linguistics. ACL policy on publication ethics.
  <https://www.aclweb.org/adminwiki/index.php/ACL_Policy_on_Publication_Ethics>
- Association for Computational Linguistics (2023). ACL 2023 policy on AI writing assistance.
  <https://2023.aclweb.org/blog/ACL-2023-policy/>
- Springer Nature. Journal editorial policies: artificial intelligence, and AI use in manuscript preparation.
  <https://www.springernature.com/gp/policies/editorial-policies>
