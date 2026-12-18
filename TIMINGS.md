# Python and R execution times

On 18 December 2026 I compared the Python scripts at `046da5a` with the experimental R scripts on
`r-scripts`. Each time is the median of seven runs after one warmup. The last column subtracts the
rounded Python median from the rounded R median.

| Command | Python (ms) | R (ms) | R minus Python (ms) |
|---|---:|---:|---:|
| Setup | 162 | 362 | +200 |
| SessionStart | 107 | 209 | +102 |
| Tool call | 107 | 207 | +100 |
| Purpose | 104 | 204 | +100 |
| Stop | 119 | 212 | +93 |
| Commit hook | 156 | 327 | +171 |
| Staged files | 143 | 301 | +158 |
| Disclosure | 103 | 207 | +104 |
| Preview | 123 | 210 | +87 |
| Doctor | 156 | 287 | +131 |
| Check | 167 | 344 | +177 |
| Reproduce | 208 | 408 | +200 |
| Archive | 176 | 384 | +208 |
| References | 157 | 131 | -26 |

Each run starts a new process for each command. The order of the two implementations alternates.
Setup creates a fresh agreement study. Simulated Codex events start a session, request `git status`
and stop after the purpose is recorded. The commit hook checks a proposed commit with the README and
session log staged. The archive command writes a zip. The reference check looks up one invented DOI
on the local test server. Network latency to doi.org is excluded.

The machine ran macOS 27.0.1 on Apple silicon with Python 3.9.6, R 4.6.2, Git 2.54.0 and uv 0.13.15.
The uv cache was populated and offline. The optional data-dict validator was available.

To repeat the comparison, put the tools on the search path and run the following command at the
repository root. It reads the Python skill from Git without switching branches.

```sh
python3 -m tests.benchmark 046da5a
```
