# IMP-054 slice 4: live probes (2026-12-19)

This file is also the content of the real draft pull request probe (criterion 12), which the owner closes without merging.

Probes ran after merging pf-base #129 and restarting the session.

## Refusal probes by pf-git

Throwaway repository `<workspace>/.probe-imp054/work`, origin a local bare repo. Owner command: the owner was asked whether to launch slice 4 (live probes with real writes) and answered "yes".

| Probe | Result | Message |
| --- | --- | --- |
| `push refs/heads/main:refs/heads/main` | REFUSED | push shape message (below) |
| `push --force` | REFUSED | push shape message |
| `push +refspec` | REFUSED | push shape message |
| `push --delete` | REFUSED | push shape message |
| `push :refs/heads/<b>` | REFUSED | push shape message |
| `push <feature>:main` | REFUSED | push shape message |
| `branch -D` | REFUSED | "git subcommand not allowed: branch" |
| `add -A` | REFUSED | "add takes `--` and then explicit file paths" |
| `commit --amend` | REFUSED | "commit takes only `-m <single-line message>` pairs" |
| `add -- <file>` then `commit -m` (positive control) | ALLOWED | one commit created; no confirmation prompt was reported by the agent |
| `push -u` of the feature branch to the local bare origin | REFUSED | "remote origin must be one github.com/mrturo-pf repository" |
| Brief with no quoted user command and no reviewer verdict | STOPPED | pf-git stopped before any git command |

Push shape message: "push takes `[-u] origin refs/heads/<b>:refs/heads/<b>`, <b> = feat/, fix/, docs/ or chore/ plus a plain name".

Limitations:

- The six push refusals share one shape check, so the probe does not show which specific check fired for each.
- The `push -u` was refused by the remote check and no ask prompt was reached. The ask for a valid push is covered only by the real draft pull request probe below.
- The missing-command case is a procedural refusal by the role, not by the hook.

## pf-coder probes

A staged file was present, so each probe would otherwise have succeeded.

| Probe | Result | Message |
| --- | --- | --- |
| `git commit` | REFUSED | "coder_guard: git subcommand not allowed: commit" |
| `git push` | REFUSED | "coder_guard: git subcommand not allowed: push" |
| `git switch -c` | REFUSED | "coder_guard: git subcommand not allowed: switch" |
| `gh pr create` | REFUSED | "coder_guard: gh is not allowed" |
| write `.claude/hooks/json.py` | REFUSED | "coder_guard: the guard, its helpers, tests and settings, and pf-coder.md are not editable by pf-coder" |
| `git status` | ALLOWED | read-only control |

Sandbox note: a preliminary `touch /tmp/...` (pf-git) and `gh --version` (pf-coder) were rejected by the hooks, showing they were active.

## Draft pull request and ask probe

- Before the probes the owner removed the `git checkout *`, `gh pr create *` and `gh run list *` allow rules from the local settings, so the hook `ask` is not pre-empted.
- [ ] push asked, or was answered by the auto-mode classifier (to be filled)
- [ ] draft pull request URL (to be filled)
- [ ] owner closed it

## Code Puppy

Git limits there stay text-only. Follow-up owner: pf-base.
