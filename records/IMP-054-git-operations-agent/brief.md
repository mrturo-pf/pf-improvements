# Brief: git operations agent

Date: 2026-12-14

Status: approved 2026-12-19; the brief is frozen 2026-12-18 with the conditions of the product, technical and security reviews applied (see `recommendation.md`, "Gate results"); corrections from here on are dated amendments or a superseding brief, not rewrites

Level: L

Scope: A dedicated agent performs git writes and `gh pr create`, and `pf-coder` can no longer do either.

Related artifacts: `records/IMP-053-cloud-read-agent/brief.md` (serialized in pf-base); `records/IMP-029-scheduler-workload-authentication/plan.md` (discovered there); `docs/agents/hardening-status.md` in `pf-base` (items 8 and 9)

Approved: 2026-12-19 by the owner (conversation, "Apruebo"), with the conditions of the product, technical and security reviews recorded in `recommendation.md` ("Gate results") and the amendments of `contract.md` section 11

Superseded-by: none

Type: security

## Objective

A dedicated git agent performs git writes (stage, commit, branch, push to a feature branch) and `gh pr create`, and `pf-coder` can no longer do either, so the author of a change cannot also publish it.

## Non-objectives

- No autonomous git: the root rule stays that no commit, push, branch, or pull request happens without an explicit user command.
- The git agent does NOT merge pull requests: `gh pr merge` stays with the user, because a merge is a production deploy.
- The pre-push workflow-run check (inspect and cancel older active runs) stays with the user; a read-only `gh run list` may be revisited later.
- No change to branch protection, required checks, or the pull request workflow.
- No new token. Replacing the broad repo-scope `gh` token with a fine-grained one stays a separate follow-up.

## Affected repositories

`pf-base` (and `pf-improvements` for the records).

## Current behavior

`pf-coder` may run `git commit`, `git push`, branch commands, and `gh pr create` in an accepted form when the brief quotes the explicit user command (`.agents/roles/pf-coder.md`, "Git"), enforced by `.claude/hooks/coder_guard.py` (the `gh pr create` form around lines 281 to 363). The same agent that writes code can therefore publish it.

## Design decisions from the intake review

- Tools: Bash only, no Edit or Write (the author cannot publish, the publisher cannot author).
- Its own git guard, listed in the `coder_guard` `GUARD_FILES`.
- `git add` only with explicit paths (never `-A`, `.`, or pathspec magic).
- Commit refuses when the staged set differs from the brief's allowed files.
- Push refuses `main`, `HEAD:main`, `+refspec`, `--force*`, `--delete`, `--mirror`, `--all`, `--tags`, `-c`, `config`, and `--no-verify`.
- The accepted `gh pr create` form moves unchanged from `coder_guard.py`.
- It acts only on an explicit user command quoted in the brief, and only after `pf-reviewer`.
- `pf-coder` keeps read-only git subcommands only; branch creation and switching move to the git agent.
- Branch protection on the server is the real control for `main`: verify whether it also applies to administrators on every repository.

## Files expected to change (pf-base, from the reader inventory)

`.agents/roles/pf-coder.md`; a new role file for the git agent; `.agents/roles/pf-orchestrator.md` (roster, delegation rules on commit, push, branch, and pull request); `.agents/shared/runtime-boundaries.md`; root `AGENTS.md` (shared rule, pre-push section, step 8); `.claude/agents/` (`pf-coder`, `pf-orchestrator`, the new agent); `.claude/hooks/coder_guard.py` and a new guard plus tests (`test_coder_guard*.py`, `test_git_writes_blocked.py`, and the `test_settings_guard.py` flip in the same pull request); `.claude/settings.json` (permissions); `.agents/catalog.yaml`; the `scripts/sync-agents.py` output; `.agents/README.md`; `docs/agents/hardening-status.md` items 8 and 9; `docs/agents/scope-check-proposal.md` (assumes `pf-coder` commits).

## Constraints

- Never in parallel with `IMP-053`: both change `.claude/hooks/readonly_bash.py`, `.claude/settings.json`, `.agents/catalog.yaml`, the orchestrator roster, `runtime-boundaries.md`, and `scripts/sync-agents.py`.
- Code Puppy (`.wibey`) has no hook for any agent. `IMP-054` is NOT blocked by it, but the Code Puppy git limits stay text-only; the follow-up owner is `pf-base`, owner.
- Guard files (`.claude/hooks/readonly_bash.py`, `coder_guard.py`, `.claude/settings.json`, `.claude/agents/pf-coder.md`, the new git guard, and the hook tests) cannot be written by `pf-coder` (`docs/agents/hardening-status.md`). Those edits are marked [OP]: the owner applies them, or the main session applies them only after the owner explicitly and narrowly opens the guard for that slice (as was done for the `IMP-029` runner tests). `pf-coder` does only the non-guard files.
- Code Puppy: the git agent is NOT generated for Code Puppy until enforcement exists there (same rule as `IMP-053`): a new unguarded publisher agent would add a gap. `pf-coder` keeps its current Code Puppy text-only git rules until then.
- Public repository: no credentials, tokens, or account identifiers in any artifact or transcript.
- Effort: 1 to 1.5 days (re-estimated at the gates from 0.5 to 1 day), still $0 of infrastructure.
- Checked 2026-12-18 with read-only `gh api`: squash merge is enabled on all 11 PF repositories, so the extra commits that refusing `--amend` produces can be squashed at merge. Queue position: rank 3 in the open-issues report of 2026-12-18; the Project field is the source and was not read here.

## Blocking conditions

1. Level L with a plan.
2. The unknown-agent fail-closed fix in `.claude/hooks/readonly_bash.py` is landed by `IMP-053`, which goes first. `IMP-054` verifies it is present and lands it only if `IMP-053` did not.
3. New hooks go into `GUARD_FILES`.
4. Serialize with `IMP-053`.
5. Check that the per-machine `settings.local.json` does not re-grant `git` or `gh`.

## Acceptance criteria

1. `pf-coder` attempts `git commit`, `git push`, and `gh pr create`, and each is rejected live by the guard, not only in unit tests.
2. The git agent completes a commit, a push to a feature branch, and a draft pull request in a probe repository; a sanitized transcript is in the plan.
3. It refuses the same operations without an explicit user command, and refuses force-push, deletion, and any push to `main`.
4. No document says `pf-coder` runs git or pull request operations.
5. The hook test suite passes on the new tree and on the reverted tree.
6. The confirmation prompt for `git push` and `gh pr create` by the git agent is probed live under the permission mode the owner uses (auto mode included), and whether `git commit` prompts is recorded; until then the docs keep the "not verified" wording. The probe of today's `pf-coder` prompt is dropped: after this item that behavior no longer exists.
7. Write probes follow the validation rule: they must target something that would otherwise succeed.
8. The acceptance text states that the Code Puppy git limits stay text-only and names the follow-up owner.
9. `scripts/sync-agents.py` produces no Code Puppy output for the git agent, and `pf-coder` keeps its current Code Puppy text-only git rules.
10. After every publish by the git agent, the orchestrator verifies the result (`git status`, `git log`, `git show --stat` against the brief's files; for a pull request the repository, head, base and draft state) before it tells the user the work is done.
11. The acceptance text states what the separation does and does not do: it guards against accidents and prompt injection at the command level in subagents; the plain main thread is outside this guard (only the `settings.json` `ask` rules apply to it), `pf-coder` can still reach `git` or `gh` through `python3 -c` or `make`, and the staged-set rule is procedural for the agent and mechanical only for the paths the hook checks. The hard controls are branch protection on the server and the hook checks of the contract.
12. The probes of slice 4 refuse `main`, force, delete and the missing quoted command on a local bare `origin` inside the workspace, and run one real draft pull request on a low-stakes `mrturo-pf` repository chosen by the owner on an explicit owner command, closed by the owner; transcripts are sanitized.
13. `docs/agents/scope-check-proposal.md` no longer assumes that `pf-coder` runs `git checkout`.

## Rollout and rollback

Rollout: one `pf-base` pull request adds the git agent and removes git from `pf-coder` together (never two publishers or none). A merge deploys nothing (`pf-base` CI runs hook tests only). Sessions must restart to load the new definitions.

Rollback: revert the pull request; the hook suite must pass on the reverted tree.

## Security trigger groups

Agent and tooling config; identity and access; outbound and host access; secrets and configuration if token or environment handling changes.

## Cost

$0 infrastructure; effort about 0.5 to 1 day (inferred). Cheaper alternative considered: leave `pf-coder` as is (it keeps the combined write-and-publish power).

## Debt with owners

- Code Puppy hook gap: `pf-base`, owner.
- Replace the broad `gh` token with a fine-grained one: owner.

Discovered in: `IMP-029` (the implementation and publish flow), 2026-12-14.

## Amendment (2026-12-19)

The brief's objective and non-objectives are scoped to git writes and `gh pr create`, and stay unchanged. The text superseded for issue operations lives in `contract.md` section 1 (row "`gh pr merge`, every other `gh` command, creating issues | the user") and section 7, and only for the allowlisted `gh issue` operations on `mrturo-pf/pf-base`, once `records/IMP-058-pf-git-issue-operations/brief.md` is accepted. Nothing above was rewritten.
