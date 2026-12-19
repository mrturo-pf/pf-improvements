# Plan: pf-git issue operations

Date: 2026-12-19

Status: intake approved 2026-12-19; provisional until the brief is frozen

Level: L

Scope: Ordered slices to let `pf-git` run a fixed allowlist of `gh issue` operations on `mrturo-pf/pf-base` only; provisional until the brief is frozen.

Related artifacts: `brief.md`; `records/IMP-054-git-operations-agent/contract.md`

Approved: pending (the owner records it when the brief is frozen)

Superseded-by: none

Effort estimate: about 1 to 1.5 days (inferred).

## Dependencies

- Blocked by: acceptance of `IMP-054` (its slice 5).
- Never in parallel with `IMP-055` slice 1a or any other change to `.claude/hooks`, `settings.json` or the roster.
- Proposed Queue rank: right after `IMP-054`, before `IMP-055` (delays `IMP-055` by 1 to 2 days, inferred); roadmap position "3c2"; the Project rank is set by the owner.
- Guard files are [OP]: `pf-coder` cannot write them; the owner applies them, or the main session applies them only after the owner explicitly and narrowly opens the guard for that slice.
- Code Puppy: `pf-git` stays `CLAUDE_ONLY`; no Code Puppy output.

## Registration

The coordination Issue is [#130](https://github.com/mrturo-pf/pf-base/issues/130). The manifest entry, `index.md`, the roadmap row (3c2) and the generated files are done (2026-12-19). The Project fields and the `Queue rank` remain the owner's. Queue rank (proposed): 4, directly after `IMP-054` and before `IMP-055`; the owner sets the Project field.

## Slices

Each slice is sized for one `pf-coder` run unless marked [OP] (owner action).

### Slice 0: records and amendments (this change)

- [x] Intake records `brief.md` and `plan.md` (2026-12-19).
- [x] Dated amendments (2026-12-19) to `IMP-054`, appended without rewriting history: `contract.md` section 1 row "creating issues | the user" and section 7 "never creates issues" (new section 12), and a pointer in the `brief.md` amendment (the superseded text lives in `contract.md` sections 1 and 7; the brief's objective and non-objectives are scoped to git writes and `gh pr create` and stay unchanged). `IMP-029` needs none.
- Exit: records exist; documentation checks pass.

### Slice 1: guard implementation, tests, docs [OP], then live probes

- [ ] [OP] `git_guard.py` issue checker with the shapes of the brief, `is_attempt` covering `gh issue`, the `ask` text, and the tests (unit and one end-to-end case); `readonly_bash.py` only if `permission_mode` is passed through.
- [ ] Docs: `pf-git` role, `runtime-boundaries.md`, `.claude/agents/pf-git.md` via `scripts/sync-agents.py`, root `AGENTS.md`, `docs/agents/hardening-status.md`.
- [ ] `permission_mode` probe and its recorded result.
- [ ] After merge and a session restart, on the owner's explicit command: live probes on one probe issue in `pf-base`, closed and not deleted (acceptance criteria 1 to 3).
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
- The `Ecosystem improvement` template lives in `pf-improvements` while improvement Issues live in `pf-base`: owner.
- Optional slice for `--body-file` (restricted drafts directory, 16 KB, sha256 in the `ask`) if the owner opens it.

## Change log

- 2026-12-19: intake. Product role APPROVED WITH CONDITIONS (Level M); technical role APPROVED WITH CONDITIONS and re-levelled to L. Owner decisions: transfer and delete excluded, `pf-base` only, one-line forms first, no assignees, no `settings.json` ask rule, before `IMP-055`, the six labels. Approved remains pending until the brief is frozen.
