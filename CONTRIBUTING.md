# Contributing

Reports of problems and suggestions are welcome as GitHub issues. Say which tool and version you used, what you
asked the agent, and what happened.

Changes to the scripts keep to Python 3.9 and the standard library, come with tests, and pass
`python3 -m unittest` at the root of the repository. Changes to the reference files cite only sources that were read
in full, and state facts about tools from their documentation for a named version.

The skill stays usable in every tool that reads Agent Skills, so the frontmatter of `SKILL.md` has only the keys of
the Agent Skills specification, and the body of `SKILL.md` stays under 500 lines.
