# Contributing

Reports of problems and suggestions are welcome as GitHub issues. Say which tool and version you used, what you
asked the agent, and what happened.

Changes to the R scripts come with tests and pass
`python3 -m unittest` at the root of the repository. Changes to the reference files cite only sources that were read
in full, and state facts about tools from their documentation for a named version.

The skill stays usable in every tool that reads Agent Skills, so the frontmatter of `SKILL.md` has only the keys of
the Agent Skills specification, and the body of `SKILL.md` stays under 500 lines.

## Testing the R branch

Install the [project dependencies](skills/linguistics-agents/references/setup.md). Python 3.9 or later
runs the tests with its standard library. The suite calls `Rscript --vanilla` on temporary projects.
See the [archive tests](README.md#tests) and [timing comparison](TIMINGS.md).

## Building the guidance edition

Edit the shared guides in `skills/linguistics-agents/references/`. In each section, put instructions that
require the full edition under `### With project tools` at the end. The build omits everything from that
heading to the next level two heading. The plugin directory refuses text with install steps, package
managers, agent instruction files, settings files or hooks. `LEFT_OUT` in `build_guidance.py` names the
guides and headings that the guidance edition leaves out for this reason, and `tests/test_release.py`
checks the built text for such words. The skill uses the task table from `SKILL.md` and the edition
comparison from this repository's README. Edit the guidance introduction and README in `guidance/`.

From this repository, build into a new directory using the amber logo from the guidance repository.

```sh
python3 build_guidance.py ../guidance-build --icon ../linguistics-research/.claude-plugin/icon.jpg
claude plugin validate ../guidance-build --profile directory --strict
agentskills validate ../guidance-build/skills/linguistics-research
```

Compare the generated files with the guidance repository before updating it. Keep the artwork and Git
history in that repository. Review any local changes and removed guides separately.
