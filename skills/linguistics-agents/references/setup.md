# Setting up a computer

Read this when the researcher installs tools, starts with a coding agent, or wants the agent to work this way in every
project. Check what is installed first (`git --version`, `python3 --version`, `R --version`, `quarto --version`). The
installation commands below are examples for the researcher to run. Explain what each installer does. Only the
researcher runs commands that ask for a password.

### With project tools

Get explicit consent before installing R or selecting another version. The project tools need R 4.2 or later.
Install the packages in a library that `Rscript --vanilla` can see outside the study's renv environment.

```r
install.packages(c("fs", "jsonlite", "processx", "digest", "zip", "curl", "stringi", "xml2"))
```

The hooks use fs, jsonlite and processx. The workflow uses digest for checksums and zip for archives.
Reference checks use curl, stringi and xml2.

## Software

| Software | Needed for | Install |
|---|---|---|
| Git | project history | On [macOS](https://git-scm.com/install/mac) run `xcode-select --install`. See [Windows](https://git-scm.com/install/windows) or [Linux](https://git-scm.com/install/linux) for other systems. |
| Python | analyses in Python | See <https://www.python.org/downloads/> or use the package manager. |
| R | project tools and analyses in R | <https://cloud.r-project.org> |
| renv | [R package versions](software_versions.md#r-packages-with-renv) | `install.packages("renv")` in R |
| Quarto | analysis documents and papers | <https://quarto.org/docs/get-started/> |
| uv | Python projects and their package versions | [Installation instructions](https://docs.astral.sh/uv/getting-started/installation/) |

Recommend only what the researcher's projects use. For specific tasks see
[Praat](textgrids.md), [ELAN](transcripts.md), [the Montreal Forced Aligner](forced_alignment.md)
and [PsychoPy](experiment_software.md). Set the name and email address
that Git records as [git.md](git.md#git-identity) describes.

## Layers of instructions

| Layer | Where | Holds |
|---|---|---|
| User instructions | each tool’s file or settings (below) | who the researcher is and how they want to work, in every project |
| This skill | installed once for each tool | the rules and guidance for research projects |
| `AGENTS.md` | each project | the project's question, data, methods and people, and the rules |

## User instructions

Agree on any preferences that apply to every project. Keep existing preferences and ask before changing
settings outside the study folder.

| Tool | Default file or setting |
|---|---|
| Claude Code | `~/.claude/CLAUDE.md` |
| Codex | `~/.codex/AGENTS.md` |
| Posit Assistant | `~/.posit/assistant/AGENTS.md` |
| GitHub Copilot | `~/.copilot/copilot-instructions.md` |
| Claude.ai | [Profile instructions](https://support.claude.com/en/articles/10185728-use-claude-s-personalization-features) |
| ChatGPT | [Custom instructions](https://help.openai.com/en/articles/8096356-chatgpt-custom-instructions) |

### With project tools

Use `assets/user_instructions.md` as a starting point. Review every setting before copying it.

## Memory

This skill keeps shared project instructions in `AGENTS.md`, decisions in
[`decisions.md`](project.md#decisionsmd) and instructions for collaborators in the README.

The researcher decides what each tool may remember. Leave memory settings unchanged.

- Claude Code uses `~/.claude/projects/<project>/memory/` by default for automatic memory.
- Codex can store memories locally.
- Posit Assistant saves personal preferences in the user file and project facts in the project file.

### With project tools

`new_project.R` writes the requested hook settings into the project. Review the hooks before granting trust.

- [Claude Code](https://code.claude.com/docs/en/security) asks about an untrusted folder in an interactive session.
- In the [Codex CLI](https://learn.chatgpt.com/docs/hooks), review new or changed project hooks under `/hooks`.
- [Posit Assistant](https://assistant.posit.co/docs/features/hooks/) runs project hooks only in a trusted workspace.

Check for a session ID in the startup message and a new row in `ai_usage.csv` for a new session.
If either is missing, check the steps above and run `Rscript --version` in the terminal the tool uses.

## Model and plan

For each session, record the selected model in the [session log](transparency.md#the-log).
Before working with personal data, check the provider’s terms for the plan in use and read
[privacy.md](privacy.md).

## Sources

- Codex documentation, project instructions. <https://learn.chatgpt.com/docs/agent-configuration/agents-md>
- Claude Code documentation, memory. <https://code.claude.com/docs/en/memory>
- Codex documentation, memories. <https://learn.chatgpt.com/docs/customization/memories>
- Posit Assistant documentation, memory. <https://assistant.posit.co/docs/features/memory/>
- Visual Studio Code documentation, custom instructions reference.
  <https://code.visualstudio.com/docs/agents/reference/custom-instructions-reference>
