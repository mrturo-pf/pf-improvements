# IMP-054: git operations contract (draft)

Date: 2026-12-18

Status: draft; not approved. Written from the brief, the plan and a read of the current `pf-coder` guard (`.claude/hooks/coder_guard.py`) and role (`.agents/roles/pf-coder.md`). It is the slice 1 contract of the plan. Nothing here is implemented, and no guard file is changed by it.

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

The git agent may create and switch branches with `git switch -c <name>` or `git checkout -b <name>` (plain names, from `main` or the current feature branch). It does not delete branches (`branch -d`, `-D`, `--delete`), rename or force-move them (`-m`, `-M`, `-f`), and does not run `reset --hard`, `clean`, `rebase`, `merge` or `cherry-pick` unless the brief quotes the command and the form is added to the guard in a later item. This is narrower than today's `pf-coder` allowlist on purpose.

## 7. Pull request

The accepted command is the whole line, unchanged from `coder_guard.py`:

`[unset HTTP_PROXY HTTPS_PROXY ALL_PROXY NO_PROXY http_proxy https_proxy all_proxy no_proxy &&] gh pr create --repo mrturo-pf/<name> --head <branch> --base main --title "<title>" --body "<body>" [--draft]`

- Long flags only, each once, no positionals, no redirections, no path to `gh`, no wrapper.
- `--base main` only; `--head` a plain branch name; title and body a single line without `@`.
- The hook answers with an "ask", so the user is prompted every time (whether the prompt appears for `git commit` and `git push` as well is a slice 1 probe, not assumed).
- It never merges, approves, closes, edits or comments (`gh pr merge|review|close|edit|comment` stay with the user), and never creates issues.

## 8. Guard design constraints

- Its own hook, listed in `GUARD_FILES` and `GUARD_DIRS` protection, with tests; the role file has Bash only, no Edit or Write.
- It starts from an exact-shape allowlist (not a blocklist of bad flags), the way the `pf-cloud-reader` wrapper line does.
- The hook is registered session-wide in `.claude/settings.json` (frontmatter hooks of `pf-*` agents do not fire inside built-in subagents, `IMP-053` finding) and the drift test requires the new agent type to carry it.
- Claude only: no Code Puppy output until enforcement exists there (`CLAUDE_ONLY` in `scripts/sync-agents.py`).
- `pf-coder`'s guard loses the git writes and `gh pr create` in the same pull request; the hook suite passes on the new tree and on the reverted tree.

## 9. Open questions for the owner

1. `git checkout *` and `git add *` are allowed without a prompt in the owner's `settings.local.json`; narrow them, or accept them while the git agent is not in place?
2. Should the git agent run `git fetch`/`git pull --ff-only` to sync a branch, or does that stay with the user?
3. Is `--amend` of an unpushed commit worth allowing, or is a new commit always required?
4. Does the confirmation prompt on `git commit` and `git push` exist? If not, is the user's quoted command in the brief enough, or should the hook ask for these as it does for `gh pr create`?
5. The item has no recommendation and no gates yet: who runs the product and technical gates, and when (IMP-053 closed, so the serialization no longer blocks it).
