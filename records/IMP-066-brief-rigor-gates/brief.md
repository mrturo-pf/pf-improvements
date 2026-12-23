# Brief: brief-rigor gates (no open questions, EARS criteria with verify commands, pre-mortem)

Date: 2026-12-22

Status: registered 2026-12-22; owner approved the registration in the conversation; Issue [#153](https://github.com/mrturo-pf/pf-base/issues/153); not started; the intake gates have not run

Level: M (role and shared-doc text only; no hook, guard or code)

Scope: Add three practices to the PF agent roles as PF-written text: (1) Gate A: a Level M or L brief reaches implementation only with zero `[NEEDS CLARIFICATION]` markers; (2) acceptance criteria in the form "WHEN <trigger> THE SYSTEM SHALL <observable response>" plus a verify command that exits 0; (3) a pre-mortem by `pf-agt-architect` for Level L only. Nothing else changes.

Related artifacts: `.agents/roles/pf-agt-planner.md`, `pf-agt-product-owner.md`, `pf-agt-architect.md`, `pf-agt-tester.md`, `pf-agt-diff-reviewer.md`, `.agents/shared/change-levels.md`, `scripts/sync-agents.py`; upstream ideas (read, not copied): `the-architect` (Gate A, Gate B, EARS, `blueprint-validator`) and `gstack` (`spec`, ETHOS "Explain the number").

Product-review: pending

Tech-review: pending

Architect: not required

Approved: pending

Superseded-by: none

Type: process

## Problem

Briefs state acceptance criteria as prose and can enter implementation with unanswered questions. A `verify` that names a file no step creates, or a decision left implicit, is found only at review or after merge.

## Objectives and acceptance criteria

1. `pf-agt-planner` and `pf-agt-product-owner` mark every open decision `[NEEDS CLARIFICATION: question]`; `pf-agt-diff-reviewer` flags a brief that reaches implementation with one remaining (no orchestrator role change). Each marker closes as an answer, a confirmed default, or an explicit non-objective.
2. Acceptance criteria of new briefs use the EARS form with one verify command each; `pf-agt-diff-reviewer` flags a criterion without a command, and a command that names a file no step creates.
3. `pf-agt-architect` runs a pre-mortem (false premises, cost, execution, the blind spot) at the intake of a Level L change; findings that survive their own rebuttal become risks or non-objectives, and one that invalidates the design returns it to the planner.
4. Existing briefs and approved records are not rewritten; the rules apply from the next intake.
5. Roles are edited only in `.agents/roles/`; `scripts/sync-agents.py` regenerates both adapters and a second run is clean; the hook suite and `Documentation links` pass.
6. Pilot: apply the rules to the next one Level M and one Level L intake and record in the plan whether they caught something; if neither did, propose removing them (the `gstack` rule: a practice that does not earn its place goes).

## Non-objectives

- No new agent, command, hook, guard rule or CI check.
- No copied upstream text; no `[NEEDS CLARIFICATION]` tooling beyond text.
- No change to who approves: the owner records `Approved:`.

## Affected repositories

`pf-base` (role and shared docs; role files are not guard paths, so `pf-agt-coder` can write them) and `pf-improvements` (records).

## Dependencies and order

- Never in parallel with `IMP-059`, `IMP-060` follow-ups or `IMP-063` slice 1 on the same role files.
- Rollback: revert the `pf-base` pull request and regenerate adapters.
- Cost: none.

## Queue

Position `3g6` in `portfolio-roadmap.md`, directly after `IMP-065` (`3g5`) and before `IMP-059`. `IMP-059` and every later item shift down in the Project `Queue rank`, which the Project owns; the owner sets it and the Project wins on a difference.
