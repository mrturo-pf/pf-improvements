# Plan: pf-git issue operations

Date: 2026-12-19

Status: approved 2026-12-20; the brief is frozen; slice 1 code written and reviewed, live probes pending

Level: L

Scope: Ordered slices to let `pf-git` run a fixed allowlist of `gh issue` operations on `mrturo-pf/pf-base` only; provisional until the brief is frozen.

Related artifacts: `brief.md`; `records/IMP-054-git-operations-agent/contract.md`

Approved: 2026-12-20 by the owner (conversation, "Lo apruebo, registra tu como tal")

Superseded-by: none

Effort estimate: about 1 to 1.5 days (inferred).

## Dependencies

- Blocked by: none (`IMP-054` released 2026-12-20).
- Never in parallel with `IMP-055` slice 1a (closed 2026-12-21) or any other change to `.claude/hooks`, `settings.json` or the roster.
- Proposed Queue rank: right after `IMP-054`, before `IMP-055` (delays `IMP-055` by 1 to 2 days, inferred); roadmap position "3c2"; the Project rank is set by the owner.
- Guard files are [OP]: `pf-coder` cannot write them; the owner applies them, or the main session applies them only after the owner explicitly and narrowly opens the guard for that slice.
- Code Puppy: `pf-git` stays `CLAUDE_ONLY`; no Code Puppy output.

## Registration

The coordination Issue is [#130](https://github.com/mrturo-pf/pf-base/issues/130). The manifest entry, `index.md`, the roadmap row (3c2) and the generated files are done (2026-12-19). The Project fields and the `Queue rank` remain the owner's. Queue rank (Project, updated 2026-12-19): `IMP-054` rank 4, `IMP-058` rank 5, `IMP-055` now 6; the Project wins.

## Slices

Each slice is sized for one `pf-coder` run unless marked [OP] (owner action).

### Slice 0: records and amendments (this change)

- [x] Intake records `brief.md` and `plan.md` (2026-12-19).
- [x] Dated amendments (2026-12-19) to `IMP-054`, appended without rewriting history: `contract.md` section 1 row "creating issues | the user" and section 7 "never creates issues" (new section 12), and a pointer in the `brief.md` amendment (the superseded text lives in `contract.md` sections 1 and 7; the brief's objective and non-objectives are scoped to git writes and `gh pr create` and stay unchanged). `IMP-029` needs none.
- Exit: records exist; documentation checks pass.

### Slice 1: guard implementation, tests, docs [OP], then live probes

- [x] (2026-12-20, owner opened the guard) `git_guard.py` issue checker with the shapes of the brief, `is_attempt` covering `gh issue`, the `ask` text, and the tests (unit and one end-to-end case); `readonly_bash.py` only if the `permission_mode` probe shows a mode is needed (the guard requires none).
- [x] Docs: `pf-git` role, `runtime-boundaries.md`, `.claude/agents/pf-git.md` via `scripts/sync-agents.py`, root `AGENTS.md`, `docs/agents/hardening-status.md`.
- [x] (2026-12-20) `permission_mode` probe and its recorded result: auto mode, no `ask` seen by the agent, no mode needed by the guard; recorded in `docs/agents/hardening-status.md`.
- [x] (2026-12-20) After merge and a session restart, on the owner's explicit command: live probes on probe issue #136 in `pf-base`, closed and not deleted (acceptance criteria 1 to 3); labels `improvement`, `coordination` and `probe` created first.
- Exit: hook suite passes on the new and the reverted tree; documents consistent; sanitized transcript recorded.

### Slice 2: close-out

- [ ] Update the coordination Issue; the owner records the acceptance.

## Rollout and rollback

Rollout: one `pf-base` pull request; a merge deploys nothing; sessions must restart. Rollback: revert the pull request; the hook suite must pass on the reverted tree.

## Validation checklist

- [ ] Hook tests pass on the new and the reverted tree.
- [ ] `python3 scripts/sync-agents.py` output consistent.
- [ ] Documentation links and language checks pass.
- [ ] No account ID, token or credential in any transcript.

## Follow-ups

- Fine-grained `gh` token: owner.
- A read-only `gh run list --repo mrturo-pf/<repository>` form for `pf-git`, to replace the owner's manual pre-push check of active workflow runs (follow-up of `IMP-054`, 2026-12-20): to be evaluated as an extra slice of this item; it reads run metadata only, never issue text, so the "no reading of issues" non-objective is unaffected; run metadata can include commit messages and branch names, so it needs its own shape and threat note if it is opened as a slice. Needs a hook and role change (guard files); the owner decides.
- Code Puppy enforcement of the git and `gh` limits (follow-up of `IMP-054`, 2026-12-20): not part of this item; a separate improvement, owner `pf-base`, to be registered when the owner decides.
- The `Ecosystem improvement` template lives in `pf-improvements` while improvement Issues live in `pf-base`: owner.
- Optional slice for `--body-file` (restricted drafts directory, 16 KB, sha256 in the `ask`) if the owner opens it.

## Change log

- 2026-12-20: the owner approved and froze the brief. Slice 1 code, tests (hook suite 1189 passed) and documents written; reviewers run; commit and pull request on the owner's explicit authorization. Still owed by the owner after merge and a session restart: the `permission_mode` probe and the live probes (acceptance criteria 1 to 3).

- 2026-12-19: intake. Product role APPROVED WITH CONDITIONS (Level M); technical role APPROVED WITH CONDITIONS and re-levelled to L. Owner decisions: transfer and delete excluded, `pf-base` only, one-line forms first, no assignees, no `settings.json` ask rule, before `IMP-055`, the six labels. Approved remains pending until the brief is frozen.
