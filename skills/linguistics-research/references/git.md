# Git and GitHub

Git keeps the history of a project. Each commit is a saved state of all its files, with a message that says what
changed, and every earlier state can be looked at again. GitHub keeps a copy online, for backup and for sharing with
collaborators, reviewers and readers. Many researchers are new to both. Explain each command the first time it comes
up, and show the researcher what a commit holds before making it.

## Everyday commands

| Command | Does |
|---|---|
| `git status` | lists the changed, new and staged files |
| `git diff` | shows the changes not yet staged. `git diff --staged` shows the staged ones |
| `git add analysis/02_models.qmd` | stages a file for the next commit |
| `git commit -m "Add by-item slopes to the duration model"` | saves the staged changes with a message |
| `git log --oneline` | lists the commits, newest first |
| `git restore --staged FILE` | unstages a file and keeps its changes |
| `git revert COMMIT` | adds a commit that undoes an earlier one, so the history stays complete |

Positron and RStudio show the same in their Git panes.

## Commits

A commit holds one change that belongs together, such as a new model, a fixed exclusion rule or a revised
section, and its message says what changed. Small commits make it easy to find when a result changed and why.
Record the session purpose and run staging and commit commands separately.
A hook checks files before a command runs, so it cannot inspect changes staged later in that same command. Commit when the researcher agrees. With active hooks,
`tools/check_project.py` checks recognised agent commits and reports
when raw data, large files or possible personal data are staged ([privacy.md](privacy.md)).

## What the agent does on its own

The agent may look (`status`, `diff`, `log`, `show`) and stage files. It commits after the researcher agrees and
pushes only when they ask. Active hooks flag common commands that can discard or rewrite work, including `push --force`,
`reset --hard`, `clean -f`, `checkout` or `restore` of changed files, `branch -D`, `rebase`, `commit --amend`,
`stash drop`, `stash clear`, `filter-branch` and `filter-repo`. When one of these is needed, explain what it would
do, and the researcher runs it themselves.

## What stays out of Git

`.gitignore` lists patterns for untracked files that Git normally ignores, including raw data, rendered HTML, package libraries and system files. Check
`git status` before every commit, and `git diff --staged --stat` for what the commit will hold.

When personal or raw data were committed by mistake, tell the researcher at once. A later commit that deletes the
file leaves it in the history. If the commit was not pushed, the researcher can undo it with
`git reset --soft HEAD~1` and unstage the file. If it was pushed, treat the data as published. The researcher
follows the data protection procedure of their institution, and removing the data from the history is their
decision.

## GitHub

A new project starts as a private repository and is made public when the researcher decides, often at submission.
After the researcher agrees, use the GitHub command line tool (`gh`) to create the repository.

```sh
gh repo create vowel-study --private --source . --remote origin
git push -u origin main
```

Collaborators are added under the repository's Settings > Collaborators.

## Large files

Git warns about files over 50 MiB, and GitHub refuses files over 100 MiB. GitHub recommends repositories under
1 GB, and strongly recommends under 5 GB. Recordings, video and large raw data therefore stay out of Git and go to
an archive ([data.md](data.md), [fieldwork.md](fieldwork.md)). `tools/config.json` sets the size above which
`check_project.py` stops a commit (`max_file_mb`, 50 by default).

## Tags

A tag names a commit, such as the state of the project at submission.

```sh
git tag -a submission-1 -m "Submitted to the journal"
git push origin submission-1
```

A GitHub release made from a tag can get a DOI from Zenodo ([reproducibility.md](reproducibility.md)).

## Sources

- GitHub Docs. About large files on GitHub.
  <https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github>
- Wilson, G., Bryan, J., Cranston, K., Kitzes, J., Nederbragt, L., & Teal, T. K. (2017). Good enough practices in
  scientific computing. *PLOS Computational Biology*, 13(6), e1005510. <https://doi.org/10.1371/journal.pcbi.1005510>
