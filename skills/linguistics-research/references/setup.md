# Setting up a computer

Read this when the researcher installs tools, starts with a coding agent, or wants the agent to work this way in
every project. Check what is installed first (`git --version`, `python3 --version`, `R --version`,
`quarto --version`). Before each installer, say what it will install, and let the researcher run any command that
asks for their password. Get explicit consent before installing R or selecting another version.

## Software

| Software | Needed for | Install |
|---|---|---|
| Git | project history | Run `xcode-select --install` on macOS, get Git for Windows from <https://git-scm.com> or use the Linux package manager (e.g. `sudo apt install git`). |
| Python | analyses in Python | Use the command line tools on macOS. On Windows or Linux use <https://www.python.org/downloads/> or the package manager. |
| R | analyses in R | <https://cloud.r-project.org> |
| renv | the R package versions of each project | `install.packages("renv")` in R |
| Quarto | analysis documents and papers | <https://quarto.org/docs/get-started/> |
| uv | Python projects and their package versions | [Installation instructions](https://docs.astral.sh/uv/getting-started/installation/) |

Install only what the researcher's projects use. Tools for specific data (Praat, ELAN, the Montreal Forced Aligner,
PsychoPy) are in [phonetics.md](phonetics.md), [experiments.md](experiments.md) and [fieldwork.md](fieldwork.md).

## Git identity

Git writes a name and an email address into every commit, and they cannot be changed afterwards without rewriting
the history. Once a repository is public, so are they. A researcher with a GitHub account can use the private
address GitHub gives them, which has the form `12345678+username@users.noreply.github.com` and is shown under
GitHub's Settings > Emails once "Keep my email addresses private" is on. Without GitHub, use an address the researcher
is willing to make public, such as the institutional one. Check the identity for this repository before committing.
Changing a global Git setting affects other projects too.

## Layers of instructions

| Layer | Where | Holds |
|---|---|---|
| User instructions | one file for each tool (below) | who the researcher is and how they want to work, in every project |
| This skill | installed once for each tool | the rules and guidance for research projects |
| `AGENTS.md` | each project | the project's question, data, methods and people, and the rules |

## User instructions

Agree on any preferences that apply to every project. Keep existing preferences and ask before changing
settings outside the study folder.

| Tool | File |
|---|---|
| Claude Code | `~/.claude/CLAUDE.md` |
| Codex | `~/.codex/AGENTS.md` |
| Posit Assistant | `~/.posit/assistant/AGENTS.md` |
| GitHub Copilot | `~/.copilot/copilot-instructions.md` |
| Claude.ai, ChatGPT | the personal preferences or custom instructions in the settings |

### With project tools

Use `assets/user_instructions.md` as a starting point. Review every setting before copying it.

## Memory

Some tools write their own notes about the researcher and their projects and read them in later sessions. A fact
that exists only there is invisible to collaborators, reviewers and other tools, so put it in `AGENTS.md`,
`decisions.md` or the README of the project.

- Claude Code keeps an automatic memory for each project in `~/.claude/projects/<project>/memory/`, on by default.
  Turn it off with `/memory`, or with `"autoMemoryEnabled": false` in `~/.claude/settings.json`.
- Codex has local memories, off by default. Leave them off.
- Posit Assistant writes to `~/.posit/assistant/AGENTS.md` when asked to remember something (`/savememory user`).
  Read that file now and then, and move project facts into the project.
- Claude.ai and ChatGPT have memory settings of their own. A researcher who uses them for research should know what
  they hold and check it in the settings.

### With project tools

`new_project.py` writes the hook settings into the project. Review the hooks before granting trust.

- Claude Code asks whether to trust the folder the first time it starts there.
- Codex lists new hooks under `/hooks`, where the researcher reviews and trusts them.
- Posit Assistant runs project hooks only in a trusted workspace.

When the hooks work, the startup message gives the session ID and `ai_usage.csv` gains a row. If neither
happens, check the steps above and that `python3 --version` works in the terminal the tool uses.

## Model and plan

Record the model selected in the tool's settings for each session. What the provider may do with the data it receives
depends on the plan and its terms. Before working with personal data, read [privacy.md](privacy.md).

## Sources

- Chacon, S., & Straub, B. (2014). Getting started: First-time Git setup. In *Pro Git* (2nd ed.).
  <https://git-scm.com/book/en/v2/Getting-Started-First-Time-Git-Setup>
- GitHub Docs. Setting your commit email address.
  <https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address>
- Astral. Installing uv. <https://docs.astral.sh/uv/getting-started/installation/>
- Claude Code documentation, memory. <https://code.claude.com/docs/en/memory>
- Codex documentation, memories. <https://learn.chatgpt.com/docs/customization/memories>
- Posit Assistant documentation, memory. <https://assistant.posit.co/docs/features/memory/>
- Visual Studio Code documentation, custom instructions reference.
  <https://code.visualstudio.com/docs/agents/reference/custom-instructions-reference>
