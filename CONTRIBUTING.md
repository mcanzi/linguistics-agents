# Contributing

Reports of problems and suggestions are welcome as GitHub issues. Say which tool and version you used, what you
asked the agent, and what happened.

Changes to the R scripts come with tests and pass
`python3 -m unittest` at the root of the repository. Changes to the reference files cite only sources that were read
in full, and state facts about tools from their documentation for a named version.

The skill stays usable in every tool that reads Agent Skills, so the frontmatter of `SKILL.md` has only the keys of
the Agent Skills specification, and the body of `SKILL.md` stays under 500 lines.

## Testing the scripts

Install the [project dependencies](skills/linguistics-agents/references/setup.md). R builds both editions and checks the inventory.
The tests use the standard library of Python 3.9 or later. The suite calls `Rscript --vanilla` on temporary projects.
See the [archive tests](README.md#tests). The suite passes simulated events to R for all five agents.
Node.js runs the Pi extension tests. To include real Hermes tool calls, set `HERMES_PYTHON` to the
interpreter that runs Hermes and, for a source checkout, `HERMES_SOURCE` to the folder containing
`hermes_cli`. Run `python3 -m unittest tests.test_hermes`. The test uses a temporary profile without a model.

After Hermes upgrades, run `hermes plugins validate skills/linguistics-agents/assets/hooks/linguistics-agents`.
Hermes 1.1.2 warns about the internal `tool_session_cwd` import. Check it against the file tools.
The public `ctx.session_cwd()` identifies the workspace but misses changes made by `cd`.

## Building the guidance edition

Edit the shared guides in `skills/linguistics-agents/references/`. In each section, put instructions that
require the full edition under `### With project tools` at the end. The build omits everything from that
heading to the next level two heading. The plugin directory refuses text with install steps, package
managers, agent instruction files, settings files or hooks. `omitted` in `build_guidance.R` names the
guides and headings that the guidance edition leaves out for this reason, and `tests/test_release.py`
checks the built text for such words. The skill uses the guide index from `SKILL.md` and the edition
comparison from this repository's README. Edit the guidance introduction and README in `guidance/`.

From this repository, build into a new directory using the icon from the guidance repository.

```sh
Rscript --vanilla build_guidance.R ../guidance-build --icon ../linguistics-research/.claude-plugin/icon.png
claude plugin validate ../guidance-build --profile directory --strict
agentskills validate ../guidance-build/skills/linguistics-research
```

Run `Rscript --vanilla inventory.R --check --guidance ../linguistics-research` before and after updating the guidance repository.
The comparison checks all generated files except the edition’s own icon. Keep the artwork and Git
history in that repository. Review any local changes and removed guides separately.
