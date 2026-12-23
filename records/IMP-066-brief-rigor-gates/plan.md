# Plan: brief-rigor gates

Date: 2026-12-22

Status: registered 2026-12-22; not started

Level: M

Scope: Ordered steps for `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 6).

## Dependencies

- Never in parallel with `IMP-059`, `IMP-060` follow-ups or `IMP-063` slice 1 on the same role files.

## Steps

- [ ] 0. Intake gates (`pf-agt-product-owner`, then `pf-agt-tech-lead`); the owner records `Approved:`.
- [ ] 1. Read the five roles and `change-levels.md`; list where each rule lands, one line per file.
- [ ] 2. Edit `.agents/roles/` (planner, product-owner, architect, diff-reviewer; the orchestrator role is a guard path and is not edited here) and `change-levels.md`; run `python3 scripts/sync-agents.py` twice.
- [ ] 3. Validate: hook suite, `check_docs.py --strict`; `pf-agt-diff-reviewer` on the diff.
- [ ] 4. Pilot on the next Level M and Level L intake; record the result under Change log.

## Change log

- 2026-12-22: registered.
