# Git

Git tracks the history of the files you add (Blischak et al., 2016, Box 1).
A commit records a snapshot of the staged content (Blischak et al., 2016, Figure 1).
A commit ID identifies that snapshot (Blischak et al., 2016, “Version Your Code”).
A branch lets you try a change while keeping the original version (Blischak et al., 2016, Box 7).

Git works locally without an account. A [remote copy](git_remotes.md) is optional.
Back up work in more than one place ([Hart et al., 2016, rule 9](data.md#sources)).

## Everyday commands

| Command | Does |
|---|---|
| `git status` | lists the changed, new and staged files |
| `git diff` | shows the changes not yet staged. `git diff --staged` shows the staged ones |
| `git add analysis/02_models.qmd` | stages a file for the next commit |
| `git commit -m "Add by-item slopes to the duration model"` | saves the staged changes with a message |
| `git log --oneline` | lists the commits, newest first |
| `git restore --staged -- FILE` | after the first commit, unstages a file and keeps its working copy |
| `git rm --cached -- FILE` | before the first commit, unstages a new file if its staged and working copies match |
| `git revert COMMIT` | adds a commit that undoes an earlier one, so the history stays complete |

## Git identity

Git records the author’s name and email address in each commit. Public repositories expose these details.
GitHub supplies a `noreply` address for authors who want to keep their email private.
A repository’s `user.email` setting takes precedence over the global setting.

## Commits

Group changes that you would undo together (Wilson et al., 2017, 5b).
Explain the reason for the change in the commit message (Blischak et al., 2016, Introduction to Version Control).

### With project tools

The agent may inspect the history and stage changes. Record the session purpose and show the staged
changes to the researcher. Commit only after the researcher agrees and push only when asked.
Run staging and commit commands separately. Active hooks run `tools/check_project.R` before recognised
commits. They cannot inspect files staged later in the same command.

## Protecting work

Commands that can discard or rewrite work include `push --force`, `reset --hard`, `clean -f`,
`checkout` or `restore` of changed files, `switch --discard-changes`, `branch -D`, `rebase`,
`commit --amend`, `stash drop`, `stash clear`, `filter-branch` and `filter-repo`. Explain what
these commands can do. If the project needs one, have the researcher run it.

## What stays out of Git

Use `.gitignore` for untracked files that should stay out of Git (Blischak et al., 2016, Box 2).
Blischak et al. (2016, Box 2) recommend keeping large unchanged data files, binaries and generated
outputs outside Git. An intermediate file can be worth versioning when collaborators would struggle
to regenerate it (Blischak et al., 2016, Box 3). This skill excludes raw data, [personal data](privacy.md)
and passwords. The researcher can inspect the proposed commit with `git status` and `git diff --staged`.

When personal or raw data were committed by mistake, tell the researcher at once. A later commit that deletes the file
leaves it in the history. Stop before pushing. Have the researcher follow the institution’s procedure for data
exposure and decide how to handle the history. The agent must never rewrite it.

## Sources

- Blischak, J. D., Davenport, E. R., & Wilson, G. (2016). A quick introduction to version control with Git and GitHub.
  PLOS Computational Biology, 12(1), e1004668.
  [doi:10.1371/journal.pcbi.1004668](https://doi.org/10.1371/journal.pcbi.1004668).
- [Hart et al. (2016)](data.md#sources) on backups.
- [Wilson et al. (2017)](project.md#sources) on keeping track of changes.

## Technical references

- Git. Command reference. <https://git-scm.com/docs>
- Chacon, S., & Straub, B. (2014). Getting started: First-time Git setup. In Pro Git (2nd ed.).
  <https://git-scm.com/book/en/v2/Getting-Started-First-Time-Git-Setup>
- GitHub Docs. Setting your commit email address.
  <https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address>
