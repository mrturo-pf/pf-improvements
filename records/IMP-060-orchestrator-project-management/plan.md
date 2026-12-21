# Plan: orchestrator project-management duties

Date: 2026-12-20

Status: approved 2026-12-20 for the reduced cut; not started

Level: L (confirmed)

Scope: Ordered slices to add the six project-management duties of the cut (1, 2, 3, 5, 6, one-line 7) to the `pf-orchestrator` role and to `workflow.md`.

Related artifacts: `brief.md`; `records/IMP-055-cloud-operator-agent/brief.md`

Approved: 2026-12-20 by the owner (conversation)

## Dependencies

- Blocked by: `IMP-055` slice 1a released or closed (satisfied: closed 2026-12-21, with owner waivers) (same role file, adapters and `sync-agents.py`; the release checklist labels its allowlist).
- Never in parallel with `IMP-055`, `IMP-058` or `IMP-059`. Owner order: after `IMP-055`, before `IMP-059`; it does not run first if `IMP-055` stalls.
- Blocks: none.

## Slices

### Slice 1: the role (`pf-base`)

- [ ] Add one rule per duty of the cut to `.agents/roles/pf-orchestrator.md`: trigger, output format, recording place. Keep tools and permissions unchanged.
- [ ] [OP] The owner regenerates the adapters with `python3 scripts/sync-agents.py` (they are guard files); a second run is clean.
- [ ] Hook suite passes, including `test_agents_hook_drift.py`.
- [ ] `pf-reviewer` and `pf-security-reviewer` on the diff.

### Slice 2: the lifecycle (`pf-improvements`)

- [ ] `workflow.md`: the release coordination checklist (migrate, deploy, verify, rollback) with the executor of each step, labels as capability and not authorization; the one-line retrospective owner and trigger in Step 6. The role is referenced, not restated.
- [ ] Both validation commands pass.

### Slice 3: dry runs and acceptance

- [ ] Sanitized dry runs in the change log: one checkpoint (real open item), scope-change control (real past decision plus an out-of-scope case), the release checklist (a real past multi-repository release); each states it shows usability only.
- [ ] Acceptance gates (`pf-tech-lead`, then `pf-product-owner`), then the owner closes.

## Validation checklist

- [ ] Acceptance criteria 1 to 7 of the brief checked.
- [ ] No register of state was added.
- [ ] Documentation links and language checks pass.

## Change log

- 2026-12-20: intake draft from the owner's review of `pf-orchestrator.md` against project-management duties. Rank placed by the owner: after `IMP-055`, before `IMP-059`.
- 2026-12-20: intake gates returned. Product: APPROVED WITH CONDITIONS (reduced cut 1, 2, 3, 5, 6, one-line 7; defer 4, 8, 9). Technical: APPROVED WITH CONDITIONS, Level L confirmed, agrees with the cut; conditions 1 to 5 added to the brief constraints, criteria rewritten (6), question 3 dropped. The follow-ups are listed in the brief ("Still open").
- 2026-12-20: the owner approved the item for the reduced cut (1, 2, 3, 5, 6, one-line 7; 4, 8, 9 deferred) and fixed the order after `IMP-055`, before `IMP-059`. Slices rewritten to the cut. Roadmap row 3e and the `IMP-059` rank text corrected.
