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

## Project checks

Run `new_project` with `--harness` once per agent. For an existing study add `--update`. Review the scripts
and any older privacy instructions in `AGENTS.md`. Setup preserves existing instructions.
An update keeps the existing language unless you specify `--language r`, `--language python` or
`--language both`. Changing it leaves earlier scripts and folders in place.

- For [Claude Code](https://code.claude.com/docs/en/security) use `--harness claude-code`. Trust the
  folder in a new interactive session and check `/hooks`.
- For [Codex](https://learn.chatgpt.com/docs/hooks) use `--harness codex`. Review and trust new or
  changed hooks under `/hooks` or Settings > Hooks.
- For [Posit Assistant](https://assistant.posit.co/docs/features/hooks/) use `--harness posit-assistant`
  and trust the workspace.
- For Pi use `--harness pi`. Review `.pi/extensions/linguistics-agents.js` before trusting the project.
  Start Pi from the project root.
- For Hermes Agent use `--harness hermes` and follow the steps below.

Run `Rscript --vanilla tools/run.R workflow doctor` in the project. It checks files and past sessions.
To test activation, start a new session and check for a new ID in `ai_usage.csv` after the first message.
In a disposable study with invented data, ask the agent to create `tools/probe.txt`. Check for a refusal
from the project hook and confirm the file is absent. If the hook did not run, check trust settings and
try `Rscript --version` in the agent’s terminal.

To remove checks, close the agent and back up the settings. Remove its name from `harnesses` in
`tools/config.json` so updates do not restore it. For Pi remove `pi_checksum` and the extension above.
For Claude Code, Codex or Posit Assistant remove only entries calling `tools/run.R` from
`.claude/settings.json`, `.codex/hooks.json` or `.posit/assistant/settings.json`, respectively.
Keep other hooks. For Hermes also remove the trusted path as described below.

## Hermes Agent

Setup records the choice in the project. Each researcher must also [enable the profile plugin](../assets/hooks/linguistics-agents/README.md),
list trusted study folders and restart Hermes. Keep personal data outside Hermes, even with a local model.

## Local analysis with Pi

Start Pi 1.12.0 with the local model selected. The terminal can ask for approval for a direct server
at `localhost`, `127.0.0.1` or `[::1]`. You can stay online. Verify that inference runs on this computer
and that the study permits [local analysis](personal_data.md). A local server can forward requests.
Check extensions and external tools too. Without a startup confirmation, use invented data.
Run private code in a separate terminal. Pi can include `!` command output and attached files
in a prompt without calling a checked tool.

Pi saves conversations unless you use `pi --no-session`. Protect them like the original records.
Approval marks the conversation private. Resuming it requires fresh approval. Never share it, open it
without the extension or resume it remotely. Old conversations may lack the marker.

Finish the session before changing model or provider, reloading, branching or compacting history.
The extension refuses these actions or requests shutdown. It checks the endpoint again before tool
calls and model requests. Avoid other extensions that route requests. Code mode is unavailable during
private analysis.
