# Remote copies of a repository

A remote repository lets collaborators share code (Blischak et al., 2016, “Share Your Code”).
Only the commits sent to the remote are backed up there (Blischak et al., 2016, Figure 3).
Check [what stays out of Git](git.md#what-stays-out-of-git) before the first push.

## Remote copies

If the project folder holds the only copy of the Git history, [back it up](data.md#raw-and-derived-data)
elsewhere (Hart et al., 2016, rule 9).

These examples assume a local branch named `main` and no remote named `origin`.
In the first, the researcher has created an empty private repository on the host.

```sh
git remote add origin https://gitlab.example.org/group/vowel-study.git
git push -u origin main
```

On GitHub, the command line tool (`gh`) creates the repository and the remote in one step.

```sh
gh repo create vowel-study --private --source . --remote origin
git push -u origin main
```

## Large files

For ordinary Git pushes, GitHub warns about files over 50 MiB and blocks files over 100 MiB
(GitHub Docs, “About large files on GitHub”). This skill keeps raw recordings outside Git.
For deposits see [language archives](archiving.md#language-archives).

### With project tools

`tools/config.json` sets the commit size limit per file (`max_file_mb`, 50 by default).
`Rscript --vanilla tools/run.R workflow doctor` reports a project without a remote.

## Tags

A tag names a commit, such as the state of the project at submission.

```sh
git tag -a submission-1 -m "Submitted to the journal"
```

With a remote, `git push origin submission-1` copies the tag there.
See [deposit and citation](archiving.md#deposit-and-citation) for a DOI.

## Sources

- [Blischak et al. (2016)](git.md#sources) on hosting a repository and working with others.
- [Hart et al. (2016)](data.md#sources) on backups.

## Technical references

- Git. Command reference. <https://git-scm.com/docs>
- GitHub CLI. gh repo create. <https://cli.github.com/manual/gh_repo_create>
- GitHub Docs. About large files on GitHub.
  <https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github>
