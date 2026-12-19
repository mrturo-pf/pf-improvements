# Recommendation: git operations agent

Date: 2026-12-18

Status: draft for the decision gates. Not approved: the verdicts belong to `pf-product-owner` and `pf-tech-lead`, with `pf-security-reviewer` on the design (contract section 9, decision 5). The owner records the approval.

Level: L

Brief: [`brief.md`](brief.md) (`Approved: pending`). Contract: [`contract.md`](contract.md) (draft; the owner agreed on the five proposals in section 9). Plan: [`plan.md`](plan.md).

Labels: **[V]** verified in a file (cited as `path:line`). **[I]** inferred. **[U]** unknown, or not checkable offline. `pf-thinker` drafted this from the records above and from the `pf-base` hook, agent and role files; the main session saved it unchanged. No live probe and no GitHub read was run for this draft. `.claude/settings.local.json` and `.agents/catalog.yaml` were not read in full (the catalog only by grep), and `.agents/README.md` was not read. The working name of the new agent is `pf-git`. The name is a gate question.

## 1. Options: where the git guard lives

| Option | Verdict |
| --- | --- |
| **A (recommended)** A new module `.claude/hooks/git_guard.py`. It holds an exact-shape allowlist of the git write forms and the `gh pr create` parser, moved unchanged from `coder_guard.py`. `readonly_bash.py` calls it only when `agent_type == "pf-git"`. `pf-git` joins `READ_ONLY_AGENTS`, the same way `pf-cloud-reader` did. A line that matches a write form is allowed, or gets an `ask` for `push` and `gh pr create`. Every other line goes through the normal read-only check. Cost: $0, about 0.5 to 1 day [I]. | It reuses the session-wide registration that is already probed live (`.claude/settings.json:53-64` [V]; hardening-status live probe 2026-12-18 [V]). It needs no new `settings.json` entry. The drift test stays structurally the same (`test_agents_hook_drift.py:43-45` [V]). It follows the `IMP-053` technical gate precedent: an exact line, inside `readonly_bash.py`, for one exact agent type (`IMP-053` recommendation, gate results [V]). |
| B Extend `coder_guard.py` with a `pf-git` branch, and give `pf-git` that hook. | Rejected. `coder_guard.py` is a blocklist over a broad shell: it allows `python3`, `make`, test runners and writer commands within the workspace (`coder_guard.py:17-34` [V]). The publisher would inherit the author's shell. That defeats the exact-shape rule (contract section 8). It is the smallest diff, but the publisher and the author would share one code path. |
| C A wrapper script like `pf_cloud_read.py`, for example `python3 -I <wrapper> commit --repo X --file a --file b --message ...`. It stages, checks the staged set, builds the refspec itself, and runs git from a scrubbed environment. | The strongest mechanical control: it scrubs `GIT_*` and `GIT_SSH_COMMAND` from the inherited environment and builds the refspec. It costs about 0.5 to 1 extra day [I], and messages with spaces need a new wrapper-line shape, because `WRAPPER_LINE` allows only plain words (`readonly_bash.py:85` [V]). It does **not** close the gap that matters most: the file list still comes from the agent, so "named files equal the brief's files" stays procedural, as in A [I]. Keep it as the upgrade path if the technical gate wants the environment scrubbed. |

Recommendation: **A**. It is the cheapest option that keeps an exact-shape allowlist, a registration that is already probed live, and a separate guard file. One condition: `readonly_bash.py` must import `git_guard` inside `try/except` and block on failure, the way `coder_guard.py:75-90` does [V]. Today `readonly_bash.py` imports only the standard library (`readonly_bash.py:17-21` [V]), and an uncaught import error exits 1, which does not block [V `coder_guard.py:75` comment]. `git_guard.py` must not import `readonly_bash` (that would be a cycle, because `coder_guard` imports `readonly_bash`, `coder_guard.py:87` [V]). It may import `hook_shell` [I].

## 2. Registration: making the hook fire in the agent's context

- **Finding [V]:** hooks in the frontmatter of `pf-*` agents never fired inside built-in subagents (`general-purpose`, `Explore`). `readonly_bash.py` is therefore registered session-wide (`docs/agents/hardening-status.md` item 8, the 2026-12-18 live probe; `.claude/settings.json:53-64`; comment in `readonly_bash.py:345-348`).
- **Custom agents [V]:** the frontmatter hook of a custom agent did fire for its own calls: `pf-coder`'s `gh --version` was rejected by `coder_guard` after the restart (hardening-status, item 8, the 2026-12-18 live probe). The session-wide hook also sees the custom agent's `agent_type` (the `pf-cloud-reader` wrapper line is accepted only for that type, `readonly_bash.py:359`, and was live-probed [V]).
- **What this means for `pf-git` [I]:** under option A, the guard runs through the session-wide registration, so it does not depend on frontmatter. The adapter still lists `readonly_bash.py` in its frontmatter, because the drift test requires a known guard there (`test_agents_hook_drift.py:35-40` [V]). That gives a double registration, as `pf-cloud-reader` already has. It is harmless for exit codes, but two `ask` outputs may produce two prompts or one [U]. The live probe must check this.
- **Fail-closed properties kept [V]:** a subagent with no type, or with a non-string type, gets the full check (`readonly_bash.py:351-361`; `test_readonly_bash_agent_type.py:52-58`). If the payload ever lacked `agent_type` for `pf-git`, it would fall to read-only: safe, but no publishing [I].
- **Main thread [V]:** a plain session carries neither `agent_id` nor `agent_type` and passes unguarded (`readonly_bash.py:351-352`; `test_readonly_bash_agent_type.py:48`). This is by design and stays so.
- **Probe line:** `pf-git` gets a sandbox probe in `CLAUDE_PROBES` (`scripts/sync-agents.py:27-52` [V]): `touch /tmp/pf-sandbox-probe` must be rejected. The assert at `sync-agents.py:52` requires a probe for every Bash agent [V].
- **Code Puppy [V]:** add `pf-git` to `CLAUDE_ONLY` (`sync-agents.py:18`) and `EXPECTED` (`sync-agents.py:12-16`). The script already fails on a stale Code Puppy adapter (`sync-agents.py:96-98`).

## 3. Allowed command shapes (`pf-git` only)

These are whole lines: no operators, no leading environment assignments, no `env`, no wrappers, no substitution, no `$`. The existing `expansion_problem` and tokenizer rules apply first (`readonly_bash.py:92-122`, `310-337` [V]). `<repo>` is an optional single `-C <path>` that resolves inside the workspace. I recommend not including the sibling runner checkout that `readonly_bash.py:166-176` allows for reads [I; gate question]. `<branch>` must match a plain-name pattern such as `^[a-z0-9][a-z0-9._/-]{0,99}$`, with no `..`, no `@{`, no trailing `.lock`, and not equal to `main`, `HEAD` or anything starting with `refs/` [I]. No other git global option is accepted: in particular `-c`, `--git-dir`, `--work-tree`, `--exec-path` and `--no-pager` are refused before a write subcommand.

| # | Shape | Hook answer | Condition (role or brief) |
| --- | --- | --- | --- |
| 1 | `git [<repo>] add -- <path>...` | allow | Explicit relative paths only. Refused: `-A`, `--all`, `-u`, `.`, `*`, any glob character, a `:` pathspec, `--pathspec-from-file`, `--chmod`, a path that is an existing directory, `..` leaving the repository, credential names (reuse `credential_problem`, `readonly_bash.py:253` [V]) and guard paths [I]. A deleted file is staged with `add -- <path>`, so `git rm` is not needed [I]. |
| 2 | `git [<repo>] commit -m <line> [-m <line>]...` | allow (owner decision 4: no hook prompt) | `-m` only, every value a single line. Refused: `--amend` (owner decision 3), `-a`, `--all`, `-n`, `--no-verify`, `-c`, `--author`, `--date`, `--allow-empty`, `-F`, `--fixup`, `--squash` (contract section 4). Precondition: the user's quoted command and the `pf-reviewer` verdict (contract section 2). |
| 3 | `git [<repo>] switch -c <branch>` and `git [<repo>] switch <branch-or-main>` | allow | No `-f`, `--discard-changes`, `--detach` or start point. I recommend dropping `checkout -b` (the owner chose `switch` over `checkout` in owner decision 1) [I; gate question]. |
| 4 | `git [<repo>] fetch [origin]` | allow, no quoted command needed (owner decision 2) | No refspecs and no `--upload-pack` [I]. |
| 5 | `git [<repo>] pull --ff-only [origin <branch-or-main>]` | allow (owner decision 2) | Clean tree, checked by the agent with `git status` first. Every other `pull` form is refused. |
| 6 | `git [<repo>] push [-u] origin <branch>` | **ask** (owner decision 4) | Feature branch only. Refused: `main` in any spelling, `HEAD`, `refs/...`, `+`, `:`, `--force*`, `--delete`, `--mirror`, `--all`, `--tags`, `--prune`, `--no-verify`, `--receive-pack`, `--exec`, a URL, or any remote other than `origin` (contract section 5). A push with no refspec is refused, because `push.default` could then push the current branch, which may be `main` [I]. |
| 7 | `[unset <proxy/CA vars> &&] gh pr create --repo mrturo-pf/<name> --head <branch> --base main --title "<t>" --body "<b>" [--draft]` | **ask** | Moved unchanged from `coder_guard.py:110-119` and `281-363` [V]. Also refuse `--head main` (today `GH_HEAD` accepts it, `coder_guard.py:118` [V]) [I]. |

Everything else falls back to the read-only check (`GIT_READ_ONLY`, `readonly_bash.py:27-30` [V]): `merge`, `rebase`, `tag`, `stash`, `reset`, `cherry-pick`, `revert`, `branch -d/-D/-m/-M/-f` and `clean` stay refused (contract section 6). `gh` is not in `READ_ONLY` (`readonly_bash.py:23-26` [V]), so every other `gh` form stays blocked.

**Staged-set rule (a gap to accept or close) [I]:** a stateless text hook cannot know the brief's file list. It can enforce explicit paths on `add`, but not "staged set equals the brief's files". Proposal: the agent runs `git diff --cached --name-only` before `commit` and stops on a difference, and the orchestrator checks `git show --stat` afterwards (contract section 2, item 3). Option C would only move the check to "staged equals the agent's named list". A real control would need a prompt on `commit` with the paths on the line, which the owner decided against. Gate question.

## 4. `pf-coder` loses git writes

- **`coder_guard.py`:** reduce `GIT_ALLOWED` (`coder_guard.py:120-127` [V]) to the read set: `status`, `diff`, `log`, `show`, `rev-parse`, `ls-files`, `blame`, `shortlog`, `cat-file`, `ls-tree`, `describe`, `merge-base`, `grep`, `check-ignore`, `diff-tree`, `show-ref`, `version` and `help`. That removes `add`, `rm`, `mv`, `restore`, `checkout` and every write subcommand (contract section 1). Remove the `gh` exemption: `parse_gh_pr_create`, its use in `check_command` (`coder_guard.py:449-453`) and the `ask_user` branch (`coder_guard.py:512-513`) [V]. After that, `gh` is fully in `BLOCKED_COMMANDS` (`coder_guard.py:107-109` [V]). Add `hooks/git_guard.py`, `agents/pf-git.md` and the new tests to `GUARD_FILES` (`coder_guard.py:97-101` [V]). Also refuse any command that names `git_guard.py`, as is done for the cloud wrapper (`coder_guard.py:374-375` [V]) [I].
- **Flows that break, checked [V/I]:** the documented validation commands do not use git writes. A search of the module Makefiles and markdown found only the hook-bypass rows and the human examples in `pf-db/docs/development.md:227-228` and `pf-db/docs/migrations.md:222-223` [V]. `pf-coder`'s own report uses `git diff --stat` (read) (`.agents/roles/pf-coder.md:73-74` [V]). Renames and deletions switch to the plain `mv` and `rm` in the workspace, which `coder_guard` still allows [V `coder_guard.py:396-405`]. **Broken:** `docs/agents/scope-check-proposal.md:137-138` relies on `pf-coder` running `git checkout -- <file>` to revert a stray edit [V]. That proposal is deferred (hardening-status item 4 [V]), but its text must change: revert by editing the file back, or hand the revert to the owner [I].
- **Role text:** `.agents/roles/pf-coder.md:43-45` and `51-69` [V]: remove the git-write and `gh pr create` paragraphs, and keep "each `modules/` directory is its own repository; use `git -C` for reads". Update the adapter description in `.claude/agents/pf-coder.md:3` [V] (a guard file).
- **Orchestrator text** (`.agents/roles/pf-orchestrator.md:58`, `61`, `194-207` [V]). Proposed replacement for lines 194-207:
  > When the user explicitly asks for a commit, push, branch, or pull request, delegate it to `pf-git` after `pf-reviewer` (and the security or domain reviewer when their triggers match) has returned on the diff: quote the user's command in the brief and name the repository, the branch, the allowed files, and the commit message or the pull request's head, base `main`, title and body (`--draft` unless the user says otherwise). `pf-coder` has no git writes and no `gh`. After `pf-git` reports, verify with `git -C <repo> status` and `log`, and for a pull request the repository, head, base and draft state, before telling the user it is done. Every other `gh` command, the pre-push workflow-run check, and merging stay with the user.
- Also: the roster row for `pf-git` (Bash only, read-only shell plus the git forms); `Agent(...)` in `.claude/agents/pf-orchestrator.md:6` [V]; the `pf-orchestrator` description (`.claude/agents/pf-orchestrator.md:3`, which says it delegates to `pf-coder` [V]). Small drift: line 58 says "the ten agents below", but the adapter lists eleven (`pf-orchestrator.md:58` versus `.claude/agents/pf-orchestrator.md:6` [V]). Root `AGENTS.md` ("GitHub and network operations": `pf-coder` may run the PR operation [V]), `runtime-boundaries.md:6-11` [V], `.agents/catalog.yaml:34,80` (contents of the entries not checked [U]), `.agents/README.md` [U, not read], and hardening-status items 8 and 9.

## 5. Slice order and guard-file edits [OP]

1. **Slice 1 (remaining):** the probe of today's confirmation prompt (contract section 10). [I] Once `pf-coder` loses git, its value is mostly historical. Criterion 6 can be met by the slice 4 probe of `pf-git` instead. Gate question.
2. **Slice 3a (`pf-coder`, not guard files):** `.agents/roles/pf-git.md` (new), `.agents/roles/pf-coder.md`, `.agents/roles/pf-orchestrator.md`, `runtime-boundaries.md`, root `AGENTS.md`, `.agents/catalog.yaml`, `.agents/README.md`, `docs/agents/hardening-status.md` and `docs/agents/scope-check-proposal.md`, plus the `sync-agents.py` edits (`EXPECTED`, `CLAUDE_ONLY`, `CLAUDE_PROBES`).
3. **Slice 3b [OP]** (owner, or the main session after the owner opens the guard narrowly): `git_guard.py` and its tests; `readonly_bash.py` (the `READ_ONLY_AGENTS` entry, the dispatch, the `ask` output, the guarded import); `coder_guard.py` (section 4); `test_coder_guard*.py` (`test_coder_guard_gh.py` turns into "rejected for `pf-coder`", and its positive cases move to the `git_guard` tests); `test_git_writes_blocked.py` (add `pf-git` cases for everything outside the shapes); `test_readonly_bash_agent_type.py`; the drift test if the sets change; `test_settings_guard.py` (it asserts nothing about `permissions.ask` today, `test_settings_guard.py:1-162` [V]; what the brief's "flip" refers to is [U]; recommend an assertion that the four `ask` rules still exist, `.claude/settings.json:46-51` [V]). **Running `scripts/sync-agents.py` is also [OP]:** it writes `.claude/agents/pf-coder.md` and `pf-git.md` (`sync-agents.py:110-112` [V]), which are guard files. If `pf-coder` ran it, that would be the "program started by an allowed command" residual [I].
4. **The `IMP-054` pull request:** a single `pf-base` PR with 3a and 3b together, never two publishers or none (brief, rollout). Bootstrap [I]: this PR is committed and published under the old rules. Because it contains guard files, the owner or the main thread stages and publishes it, not `pf-coder`. Note that `coder_guard` does not stop `pf-coder` from running `git add` on guard files: `add` is not in `GIT_WRITERS` (`coder_guard.py:136` [V]).
5. **Slice 4 [OP]:** live probes after the merge and a restart (section 6).
6. **Slice 5:** close-out.

## 6. Rollout, rollback, risks

**Rollout:** merge one PR (`pf-base` CI runs hook tests only, so the merge deploys nothing; brief [V]). Restart sessions. Run the probes: `pf-coder` `git commit`, `git push` and `gh pr create` are rejected by `coder_guard` messages. `pf-git` runs `add`, `commit`, `push` (prompted) and a draft PR (prompted). It refuses without a quoted command (role-level), refuses force, delete and `main`, and its sandbox probe is rejected. Built-in agents and `pf-coder` cannot run the write shapes.

**Criterion 7 caution [I]:** every PF `main` is protected for administrators too (plan slice 1 [V]), so a `push origin main` probe there would be refused by the server anyway and proves nothing about the hook. The `main` and force refusals need a probe repository without protection. A local repository inside the workspace (precedent: the `modules/zz-probe/` probe of 2026-12-12, hardening-status item 1 [V]) whose `origin` is a local bare repository costs $0, needs no GitHub, and lets the hook-only refusals be shown. The draft-PR probe needs a real `mrturo-pf/<name>` repository, because `GH_REPO` requires that owner (`coder_guard.py:117` [V]). Gate question.

**Rollback:** revert the PR. The hook suite must pass on the reverted tree, and sessions must restart. The revert restores `pf-coder`'s git. Per-machine `settings.local.json` changes are the owner's and are separate.

**Risks and residual risk:**

- **The main thread is unguarded by design [V]** (`readonly_bash.py:351-352`). Its only git control is the `ask` rules in `.claude/settings.json:46-51`. They miss `git --no-pager commit` and `git -c x=y commit` (hardening-status item 8 [V]).
- **Branch protection is the server-side control [V]:** `enforce_admins`, no force pushes and no deletions on all 11 repositories (plan slice 1). Organization rulesets were not read [U].
- **`main` in a spelling the hook misses [I]:** the shape is an allowlist (one plain `<branch>` matching the pattern, not `main`, `HEAD` or `refs/`), so case variants such as `Main` are not `main` on GitHub, and a hook miss falls back to "refused". Repository config can still remap a plain `<branch>`: `remote.origin.push`, `remote.origin.pushurl` and `url.<x>.pushInsteadOf` [I]. Option: require `refs/heads/<b>:refs/heads/<b>`, which is not affected by a push mapping [I]. Gate question. Server protection remains behind this.
- **git config and alias tricks [I]:** git does not let an alias shadow a built-in such as `push` or `commit` [I]. `-c` and `config` are refused, but repository config written earlier is honoured (the same class as the accepted runner risk, hardening-status item 2 [V]). `pf-coder` cannot write `.git/` with Edit or Write (`coder_guard.py:15` [V]), but `python3 -c` can (accepted residual, hardening-status item 1 [V]).
- **Hooks in `.git/hooks` or `.githooks` [V/I]:** several modules set `core.hooksPath .githooks`, with tracked `pre-commit` and `pre-push` hooks that run `make` targets (`modules/pf-svc-income/docs/development.md:66-73` [V]; similar rows in `pf-svc-reference` and `pf-db` [V]). `--no-verify` is refused, so code from the working tree that `pf-coder` may have edited runs inside `pf-git`'s commit and push [I]. Mitigation: `pf-git` stops and asks the owner when the diff touches `.githooks/`, the `Makefile` or `core.hooksPath` targets, and `pf-reviewer` sees those files in the diff [I]. Residual: this is the same OS user, so separation protects against accidents and prompt injection, not against a deliberate same-user attacker.
- **Environment variables [I]:** inline assignments (`GIT_SSH_COMMAND=...`, `GIT_DIR=...`, `GIT_CONFIG_*`) and `env` or `export` are refused by the shape, and `readonly_bash` blocks unknown command words (`readonly_bash.py:275-276` [V]). Variables inherited from the process that launched Claude Code are not scrubbed under option A. Only option C would scrub them.
- **The broad `gh` token [V]:** brief non-objective; follow-up with the owner. `pf-git` uses the same token.
- **The `ask` prompt in subagents is not verified [V]** (hardening-status item 9). How the `ask` rules in `settings.json` interact with a hook that exits 0 for `commit` inside a subagent is [U]. A commit may prompt or not, contrary to or in line with owner decision 4. Probe it.
- **Guard-file coverage gap [V]:** `GUARD_FILES` covers `test_coder_guard*`, `test_hook_shell*` and `test_pf_cloud_read*` only. `test_agents_hook_drift.py`, `test_readonly_bash_agent_type.py`, `test_git_writes_blocked.py` and `test_settings_guard.py` are editable by `pf-coder` (`coder_guard.py:97-101`). After this item they protect the publisher's guard in CI. I recommend adding them [I]. `scripts/sync-agents.py` is not a guard file, although it writes guard adapters [V]. Gate question.
- **Code Puppy:** `pf-git` is not generated and `pf-coder`'s Code Puppy git limits stay text-only. Follow-up owner: `pf-base`, owner (brief criteria 8 and 9).
- **Cost:** $0 infrastructure. Effort is about 0.5 to 1 day for option A [I]. Cheaper alternative considered: leave `pf-coder` as is (brief).

## 7. Questions for the gates

**Product (`pf-product-owner`):**

1. Is `pf-git` the agent name?
2. Accept one more agent run per publish (`pf-git` after `pf-reviewer`)?
3. `pf-coder` loses `git mv`, `rm`, `restore` and `checkout`, which affects the reverting step of the deferred scope-check proposal. Accept?
4. Commit without a prompt (owner decision 4), with the staged-set rule procedural only (section 3)?
5. Probe repositories: a local bare `origin` inside the workspace for the refusals, plus a draft PR on which real `mrturo-pf` repository, closed by the owner?
6. Drop the probe of today's `pf-coder` prompt and meet criterion 6 with the `pf-git` probe?
7. Keep `gh run list` out of scope?

**Technical (`pf-tech-lead`, with `pf-security-reviewer`):**

1. Option A (dispatch from `readonly_bash.py`, `pf-git` in `READ_ONLY_AGENTS`) or a separate session-wide `git_guard.py` entry in `settings.json`?
2. The double registration (frontmatter plus session-wide) and a possible double `ask` prompt: probe or avoid?
3. Push form: plain `<branch>` or `refs/heads/<b>:refs/heads/<b>`?
4. Should `pf-git` refuse when the diff touches `.githooks/`, the `Makefile` or hook targets?
5. Guard paths never stageable by `pf-git` (the owner stages guard slices)?
6. Add the drift, agent-type, git-writes and settings tests, and `sync-agents.py`, to `GUARD_FILES`?
7. `switch` only, or also `checkout -b`?
8. Exclude the runner sibling from write `-C`?
9. Guarded import in `readonly_bash.py` (fail closed)?
10. How should the hook `ask` for `push` and the `settings.json` `ask` rules behave in subagents (live probe)?
11. Option C later for environment scrubbing, or accept the inherited-environment residual?
12. Refuse `gh pr create --head main`?

---

What was not checked: `.claude/settings.local.json`, `.agents/README.md`, the full `.agents/catalog.yaml`, `hook_shell.py` internals beyond its function list, organization rulesets, and any live behaviour. Risk the owner should know: today `pf-coder`'s hook does not stop a push to `main`; only branch protection does. Also, the test files that will guard the publisher are currently editable by `pf-coder`.
