# Git

Git keeps the history of a project. Each commit is a saved state of all its files, with a message that says what
changed, and every earlier state can be looked at again. Git runs on the researcher's computer and needs no account. A
remote copy on a host such as GitHub, Codeberg or a university GitLab keeps a backup and lets collaborators, reviewers
and readers see the project. It is optional. Many researchers are new to all of this. Explain each command the first
time it comes up, and show the researcher what a commit holds before making it.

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

Positron and RStudio show the same in their Git panes.

## Git identity

Git writes a name and an email address into every commit, and they cannot be changed afterwards without rewriting
the history. Once a repository is public, so are they. A researcher with a GitHub account can use the private
address GitHub gives them, which has the form `12345678+username@users.noreply.github.com` and is shown under
GitHub's Settings > Emails once "Keep my email addresses private" is on. Without GitHub, use an address the researcher
is willing to make public, such as the institutional one. Check the identity for this repository before committing.
Changing a global Git setting affects other projects too.

## Commits

A commit holds one change that belongs together, such as a new model, a fixed exclusion rule or a revised section, and
its message says what changed. Small commits make it easy to find when a result changed and why. Record the session
purpose and run staging and commit commands separately. Inspect the staged changes for raw data,
identifiers and large files before committing ([privacy.md](privacy.md)).

### With project tools

Active hooks run `tools/check_project.py` before recognised commits. They cannot inspect files
staged later in the same command.

## What the agent does on its own

The agent may look (`status`, `diff`, `log`, `show`) and stage files. It commits after the researcher agrees.
Commands that can discard or rewrite work include `push --force`,
`reset --hard`, `clean -f`, `checkout` or `restore` of changed files, `branch -D`, `rebase`, `commit --amend`,
`stash drop`, `stash clear`, `filter-branch` and `filter-repo`. Explain what these commands can do.
If the project needs one, have the researcher run it.

### With project tools

The agent pushes only when the researcher asks.

## What stays out of Git

`.gitignore` lists patterns for untracked files that Git normally ignores, including raw data, rendered HTML, package
libraries and system files. Check `git status` before every commit, and `git diff --staged --stat` for what the commit
will hold.

When personal or raw data were committed by mistake, tell the researcher at once. A later commit that deletes the
file leaves it in the history. Stop before pushing. If only the latest local commit introduced the file, the researcher
can remove it from the index with `git rm --cached -- FILE`, add an ignore rule, check the staged changes
and run `git commit --amend --no-edit`. The command replaces even a first commit and keeps the working copy.
The old commit may still be recoverable. If earlier commits or other branches contain the file,
ask the institution for help with the history. If it was pushed, treat the data as published. The researcher
follows the data protection procedure of their institution, and removing the data from the history is their
decision.

## Remote copies

Without a remote, the project folder holds the only copy of the Git history. Back up that folder like any
other research data, for example to the institution's storage.

A remote is a copy of the repository on a server. Ask which host the institution recommends for research. Some
universities run their own GitLab. A remote starts private and is made public when the researcher decides, often
at submission. These examples show how the researcher can connect a project to a remote and push the
first commit. The first example assumes the researcher has created an empty private repository on the host.

```sh
git remote add origin https://gitlab.example.org/group/vowel-study.git
git push -u origin main
```

On GitHub, the command line tool (`gh`) creates the repository and the remote in one step.

```sh
gh repo create vowel-study --private --source . --remote origin
git push -u origin main
```

Each host adds collaborators in the settings of the repository.

## Large files

GitHub warns about files over 50 MiB and refuses files over 100 MiB. GitHub recommends repositories under 1 GB, and
strongly recommends under 5 GB. Other hosts set their own limits. Recordings, video and large raw data therefore stay
out of Git and go to an archive ([data.md](data.md), [fieldwork.md](fieldwork.md)).

### With project tools

`tools/config.json` sets the commit size limit per file (`max_file_mb`, 50 by default).
`python3 tools/workflow.py doctor` reports a project without a remote.

## Tags

A tag names a commit, such as the state of the project at submission.

```sh
git tag -a submission-1 -m "Submitted to the journal"
```

With a remote, `git push origin submission-1` copies the tag there. Zenodo gives a DOI to an uploaded archive of
the project, or to each release of a GitHub or GitLab repository ([reproducibility.md](reproducibility.md#archiving)).

## Sources

- Wilson, G., Bryan, J., Cranston, K., Kitzes, J., Nederbragt, L., & Teal, T. K. (2017). Good enough practices in
  scientific computing. PLOS Computational Biology, 13(6), e1005510. <https://doi.org/10.1371/journal.pcbi.1005510>

## Technical references

- Chacon, S., & Straub, B. (2014). Getting started: First-time Git setup. In Pro Git (2nd ed.).
  <https://git-scm.com/book/en/v2/Getting-Started-First-Time-Git-Setup>
- GitHub Docs. Setting your commit email address.
  <https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-personal-account-on-github/managing-email-preferences/setting-your-commit-email-address>
- GitHub Docs. About large files on GitHub.
  <https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github>
