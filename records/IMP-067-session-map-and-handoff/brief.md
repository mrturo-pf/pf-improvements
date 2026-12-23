# Brief: measured session map and handoff format

Date: 2026-12-22

Status: registered 2026-12-22; owner approved the registration in the conversation; Issue [#154](https://github.com/mrturo-pf/pf-base/issues/154); not started; the intake gates have not run

Level: M (documentation and one measurement; no hook, guard or code)

Scope: Measure first, then decide. (a) Measure how much the PF agents re-read the workspace at the start of a task (before and after, local, no promised numbers). (b) Only if the measurement justifies it, add a short "what lives where, and what not to open" map and a one-page handoff format for improvements that span sessions. Nothing is injected automatically.

Related artifacts: `modules/INDEX.json`, `scripts/update-workspace.py`, `.agents/roles/pf-agt-code-explorer.md`, `.agents/roles/pf-agt-orchestrator.md` (checkpoint duty of `IMP-060`); upstream ideas (read, not copied): `token-architect` (short map, `antes-y-despues`, `traspaso.md`), `gstack` (`context-save`).

Product-review: pending

Tech-review: pending

Architect: not required

Approved: pending

Superseded-by: none

Type: process

## Problem

Each session and each explorer starts by reading `AGENTS.md` files and directories again. There is no measure of that cost and no standard handoff when an improvement continues in another session; checkpoints live in the owner's private memory.

## Objectives and acceptance criteria

1. WHEN the measurement runs on three recurring tasks, THE SYSTEM SHALL record files read and tokens used with and without the map, on the same task, locally; verify: the numbers are in the plan and no figure is quoted from upstream.
2. If the saving is not clear, the improvement closes without the map (Closed, evidence kept); a map nobody needs is not added.
3. If it proceeds, the map is one file of at most 100 lines under `docs/agents/`, generated or checked against `modules/INDEX.json`, with a "do not open" list; verify: `check_docs.py --strict` passes.
4. The handoff format is one template in `pf-improvements` (done, next, verify commands, open decisions); no secrets, no personal data.
5. No hook, `SessionStart` injection or guard change in this improvement; if wanted, it is a separate intake that reads the measurement.

## Non-objectives

- No plugin install and no copied upstream files; no automatic indexing engine.
- No state register that duplicates the Project or the Issues.

## Affected repositories

`pf-base` (docs) and `pf-improvements` (template and records).

## Dependencies and order

- Does not depend on `IMP-066`; the two touch different files. Never in parallel with `IMP-059` on `AGENTS.md` or role files.
- Rollback: revert the documentation pull request.
- Cost: none beyond the tokens of the measurement.

## Queue

Position `3g7` in `portfolio-roadmap.md`, directly after `IMP-066` (`3g6`) and before `IMP-059`. `IMP-059` and every later item shift down in the Project `Queue rank`, which the Project owns; the owner sets it and the Project wins on a difference.
