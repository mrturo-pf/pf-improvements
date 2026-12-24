# IMP-054: git operations contract

Date: 2026-12-18

Status: approved 2026-12-19 with the section 11 amendments; implemented in pf-base #129. Original status (2026-12-18): draft; the owner agreed on five proposals (section 9), but the contract as a whole was not approved. Written from the brief, the plan and a read of the current `pf-coder` guard (`.claude/hooks/coder_guard.py`) and role (`.agents/roles/pf-coder.md`). It is the slice 1 contract of the plan.

## 1. Who may do what

| Operation | Today | After this item |
| --- | --- | --- |
| Read git (`status`, `diff`, `log`, `show`, `blame`, `ls-files`, `rev-parse`, ...) | `pf-coder`, readers | unchanged; `pf-coder` keeps them |
| Stage (`add`, `rm`, `mv`), `restore`, `checkout` of files | `pf-coder` | `pf-coder` loses them; the git agent stages with explicit paths only |
| `commit`, `branch`, `switch`, `merge`, `rebase`, `tag`, `stash`, `fetch`, `pull`, `reset`, `cherry-pick`, `revert` | `pf-coder`, on an explicit user command in the brief | the git agent only, same condition |
| `push` to a feature branch | `pf-coder`, on an explicit user command | the git agent only, same condition |
| `gh pr create` (one fixed form) | `pf-coder`, behind a hook prompt | the git agent only, same form, same prompt |
| `gh pr merge`, every other `gh` command, creating issues | the user | the user (no change) |
| Pre-push check of active workflow runs and cancellation | the user | the user (no change); a read-only `gh run list` may be a follow-up |

The author of a change cannot publish it: `pf-coder` writes and the git agent publishes, never the same agent, and never without a quoted user command.

## 2. Preconditions for any write

1. The brief quotes the user's explicit command for that exact operation (commit, push, or pull request) and names the repository.
2. `pf-reviewer` has returned a verdict on the diff (and the security or domain reviewer where their triggers match).
3. The git agent re-reads the state (`git status`, `git diff --cached --stat`) before it acts and reports it after.
4. Without 1, the agent stops and asks; it never infers consent from an earlier command, from a previous turn, or from a report of another agent.

## 3. Staged-set rule

- `git add` takes explicit file paths only: no `-A`, `--all`, `.`, `-u`, `*`, directories, `:`-pathspec magic, `--pathspec-from-file` or `--chmod`.
- Before `git commit`, the staged set (`git diff --cached --name-only`) must equal the brief's allowed files. A file outside the brief, or a missing one, stops the commit.
- Never staged: credential-looking files (names the existing guard already treats as credentials) and any file under a guard path, unless the brief is the owner's own guard-file slice.

## 4. Commit

- Conventional Commits in English, several `-m` flags (multi-line shell input is rejected), ending with the session attribution lines.
- Refused: `--no-verify` and the short `-n`, `--amend` of a commit that was already pushed, `-c`/`--config` and `config`, `--author` or `--date` rewrites, `-a`/`--all` (it would bypass the staged-set rule), `--allow-empty`.

## 5. Push

- Only `git push [-u] origin <feature-branch>`, where the branch is a plain name that is not `main`.
- Refused: a push to `main` by any spelling (`main`, `HEAD:main`, `refs/heads/main`, a refspec whose destination is `main`), any `+refspec`, `:`-refspecs, `--force*`, `--delete`, `--mirror`, `--all`, `--tags`, `--prune`, `--no-verify`, `-c`, `config`, `--receive-pack`, `--exec`, and pushing to a URL or a remote other than `origin`.
- Finding to fix: today `pf-coder` is not stopped by the hook from running `git push origin main`; only branch protection on the server stops it (checked 2026-12-18: enforced for administrators on all 11 repositories). The new guard blocks it locally as well, so the control does not rest on the server alone.
- Before a push, the pre-push check of the root `AGENTS.md` (inspect and cancel older active runs of the same workflow, branch and repository) stays with the user, who runs it or confirms it in the brief.

## 6. Branches

The git agent may create and switch branches with `git switch -c <name>` (plain names, from `main` or the current feature branch); `git checkout -b` is not allowed (decision of the gates, 2026-12-18). It does not delete branches (`branch -d`, `-D`, `--delete`), rename or force-move them (`-m`, `-M`, `-f`), and does not run `reset --hard`, `clean`, `rebase`, `merge` or `cherry-pick` unless the brief quotes the command and the form is added to the guard in a later item. This is narrower than today's `pf-coder` allowlist on purpose.

## 7. Pull request

The accepted command is the whole line, unchanged from `coder_guard.py`:

`[unset HTTP_PROXY HTTPS_PROXY ALL_PROXY NO_PROXY http_proxy https_proxy all_proxy no_proxy &&] gh pr create --repo mrturo-pf/<name> --head <branch> --base main --title "<title>" --body "<body>" [--draft]`

- Long flags only, each once, no positionals, no redirections, no path to `gh`, no wrapper. Deliberate deviation from "unchanged": `--head` uses the same branch pattern as `push` and refuses `main` and `HEAD`, so the form gets strictly narrower.
- `--base main` only; `--head` a plain branch name; title and body a single line without `@`.
- The hook answers with an "ask", so the user is prompted every time (whether the prompt appears for `git commit` and `git push` as well is a slice 1 probe, not assumed). (2026-12-19: probed outside auto mode, commit, push and `gh pr create` each prompted and the owner denied them; auto mode unresolved, owner follow-up; see slice4-probes.md)
- It never merges, approves, closes, edits or comments (`gh pr merge|review|close|edit|comment` stay with the user), and never creates issues.

## 8. Guard design constraints

- Its own hook, listed in `GUARD_FILES` and `GUARD_DIRS` protection, with tests; the role file has Bash only, no Edit or Write.
- It starts from an exact-shape allowlist (not a blocklist of bad flags), the way the `pf-cloud-reader` wrapper line does.
- The hook is registered session-wide in `.claude/settings.json` (frontmatter hooks of `pf-*` agents do not fire inside built-in subagents, `IMP-053` finding) and the drift test requires the new agent type to carry it.
- Claude only: no Code Puppy output until enforcement exists there (`CLAUDE_ONLY` in `scripts/sync-agents.py`).
- `pf-coder`'s guard loses the git writes and `gh pr create` in the same pull request; the hook suite passes on the new tree and on the reverted tree.

## 9. Owner decisions (2026-12-18, conversation: "Estoy de acuerdo" with the five proposals)

1. `settings.local.json`: remove `git checkout *` (it can discard uncommitted work and has no guard behind it; use `git switch *` to change branch); keep `git add *`. The owner applies it on the owner's machine; no agent edits that file.
2. Sync: the git agent may run `git fetch` (no quoted command needed, it does not change the working tree) and `git pull --ff-only` (only with a clean tree; it fails and does nothing if it is not a fast-forward). Any other `pull` form is refused.
3. `--amend` is refused always: a new commit every time, because an amend changes content the reviewer already saw and forces the guard to know what is pushed. Extra commits are squashed at merge where the repository allows it.
4. Prompts: the confirmation prompt is not assumed from the harness (today `pf-coder`'s hook lets `commit` and `push` through without asking; only `gh pr create` asks). The git agent's hook must ask on every `push` and every `gh pr create`; `commit` relies on the quoted user command and the staged-set rule. The live probe of today's behavior is still to run (slice 1), on the owner's explicit command and in a probe repository. (2026-12-19: probed outside auto mode, commit, push and `gh pr create` each prompted and the owner denied them; auto mode unresolved, owner follow-up; see slice4-probes.md)
5. Gates: the orchestrator runs them with `pf-product-owner` and `pf-tech-lead` (Level L), after a `pf-thinker` recommendation, with `pf-security-reviewer` on the design (it touches guard files). They run now, once PR #146 and PR #147 are merged so the gates read the current contract. The owner records the approval; no agent writes it. Slices 3 and 4 wait for that approval.

## 10. Still open

- The live probe of the confirmation prompt for `git commit`, `git push` and `gh pr create` (needs the owner's command and a probe repository). (2026-12-19: probed outside auto mode, commit, push and `gh pr create` each prompted and the owner denied them; auto mode unresolved, owner follow-up; see slice4-probes.md)
- The rulesets of the organization and whether every repository requires the same checks (not read on 2026-12-18; done 2026-12-20, see the 2026-12-20 entry of `plan.md`).

## 11. Amendments from the gates (2026-12-18, proposals pending the owner's approval of the item; approved 2026-12-19)

- Every write shape takes one mandatory, absolute `-C` that resolves inside the workspace (never the runner sibling) and is a repository top level; `add` paths resolve against it.
- The shape list is an exact-shape allowlist only; abbreviated long options (`--forc`) are not accepted by construction.
- Push: `git push [-u] origin refs/heads/<b>:refs/heads/<b>`, `<b>` starting with `feat/`, `fix/`, `docs/` or `chore/`; no `heads/`, `tags/` or `remotes/` segments; the same branch pattern for `gh pr create --head`.
- The hook itself reads the staged set at `commit` and the outgoing diff at `push`, and refuses credential names, guard paths, `.github/workflows/**`, `.claude/**`, `.githooks`, `.gitmodules`; the file list goes in the `ask` text of `push`; the `ask` text of `gh pr create` names the repository, the head branch and the draft state (that line has no repository path, so it cannot list files).
- Before `commit` and `push` the paths `.githooks`, `scripts/quality`, `Makefile` and `.git/hooks` must be clean; otherwise the agent stops and asks the owner. The same-user residual is recorded in `hardening-status.md`.
- `pull` is limited to `origin main` or the upstream branch with `--ff-only` and a clean tree.
- The guard only exits 0, asks, or exits 2; it never emits `allow`.
- (Implementation review, 2026-12-19) The push check reads every path of every outgoing commit (`origin/main..<branch>`), not the net diff, and also refuses `.github/**`, `*.mk` and `.gitattributes`; `fetch` and `pull` require `origin` to be the only remote and an `mrturo-pf` URL; commit and push also require `core.hooksPath` unset or `.githooks` and the shared hook scripts clean.

## 12. Amendment (2026-12-19): issue operations move to IMP-058

In section 1, the row "`gh pr merge`, every other `gh` command, creating issues | the user" and the sentence "never creates issues" in section 7 are superseded, once `records/IMP-058-pf-git-issue-operations/` is accepted, for the allowlisted `gh issue` verbs (create, edit, comment, close, reopen, pin, unpin, lock, unlock; labels) on `mrturo-pf/pf-base` only: those verbs leave that row. `gh pr merge`, every other `gh` command, delete and transfer stay with the user. Until then the text above stands. Nothing above was rewritten.

Second amendment (`IMP-062`, released 2026-12-22): the row and the sentence are also superseded for the single form `gh project item-edit 1 --owner mrturo-pf --url <issue URL> --field Status --value <option>` (fixed option names; no read form, no node ids, no other `gh project` verb). Every other `gh project` command stays with the user.

Third amendment (`IMP-065`, implementation 2026-12-24, pending release): the row and the sentence are also superseded for two more forms on an Issue of `mrturo-pf/pf-base` only: `gh project item-add 1 --owner mrturo-pf --url <issue URL>` and `gh project item-edit 1 --owner mrturo-pf --url <issue URL> --field "Queue rank" --number <1-999>`. No read form, no node ids, no other `gh project` verb.

## 13. Close-out (2026-12-19)

The contract was approved with the section 11 amendments and implemented in pf-base #129. Slice 4 probed the prompts outside auto mode (see `slice4-probes.md`): `commit`, `push` and `gh pr create` each prompted and the owner denied them. Auto mode is unresolved and stays an owner follow-up, as do the organization rulesets and the `gh run list` pre-push check.

The plan change log of 2026-12-19 records the acceptances below.

- Technical acceptance: ACCEPTED WITH CONDITIONS.
- Product acceptance: ACCEPTED WITH CONDITIONS.
- The owner accepted the criterion 6 shortfall (the `ask` was reported by the owner outside auto mode only) and the criterion 9 deviation.
- The owner owns the follow-ups (the `gh run list` pre-push check; the `ask` inside auto mode was probed 2026-12-20, see `plan.md`; the organization rulesets check was done 2026-12-20) and accepted slice 5.
- Decision (owner, 2026-12-19, replaces the earlier policy "publish only outside auto mode"): `pf-git` also works in auto mode. As of 2026-12-19 the classifier might answer the `ask` in auto mode (unproven), so the human confirmation was not guaranteed there; the owner accepts this residual (the 2026-12-20 re-probe saw prompts reach the owner; see `plan.md`). Remaining controls: the owner's quoted command, the hook's command and branch checks, branch protection and the reviewers. The `ask` probe inside auto mode was done 2026-12-20.
- Update 2026-12-20: slice 5 closed by the owner's order (Project status Released); the organization rulesets check is done (see `plan.md`).
