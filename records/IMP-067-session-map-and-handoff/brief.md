# Brief: measured session map

Date: 2026-12-22

Status: registered 2026-12-22; owner approved the registration in the conversation; Issue [#154](https://github.com/mrturo-pf/pf-base/issues/154); brief approved 2026-12-22; not started

Level: M (documentation and one measurement; no hook, guard or code)

Scope: Measure first, then decide. (a) Measure how much the PF agents re-read the workspace at the start of a task (before and after, local, no promised numbers). (b) Only if the measurement justifies it, add a short "what lives where, and what not to open" map (no separate handoff format: the checkpoint format of the orchestrator role is reused). Nothing is injected automatically.

Related artifacts: `modules/INDEX.json`, `scripts/update-workspace.py`, `.agents/roles/pf-agt-code-explorer.md`, `.agents/roles/pf-agt-orchestrator.md` (checkpoint duty of `IMP-060`); upstream ideas (read, not copied): `token-architect` (short map, `antes-y-despues`, `traspaso.md`), `gstack` (`context-save`).

Product-review: approved with conditions (pf-agt-product-owner, 2026-12-22; conditions applied below)

Tech-review: approved with conditions (pf-agt-tech-lead, 2026-12-22; blocking conditions 1 to 6 applied below)

Architect: not required

Approved: 2026-12-22 by the main session on the owner's conversation order (the owner agreed to approval if the gates passed): both gates passed with conditions, all applied here. Reserved owner decisions taken as proposed by the gates: saving threshold of a median 20% total input-token drop; the separate handoff template is dropped (the owner may re-level to L to keep it).

Superseded-by: none

Type: process

## Problem

Each session and each explorer starts by reading `AGENTS.md` files and directories again. There is no measure of that cost and no standard handoff when an improvement continues in another session; checkpoints live in the owner's private memory.

## Objectives and acceptance criteria

1. Before any run, the plan records: the three recurring read-only tasks and their exact prompt text; the token source (the `usage` fields of each run's subagent transcript: `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `output_tokens`); the file-read count (distinct paths from `Read` and from Bash reads such as `cat` and `rg`); at least two runs per arm with the same model, prompt and workspace commit; the Claude Code version; and the pass threshold: a median total input-token drop of at least 20% across the three tasks, no loss of correctness, the map's own tokens counted against the "with map" arm. Only aggregated numbers enter the plan (no transcript excerpts, session ids or paths outside the repository). Check: the plan holds these items before step 2.
2. If the threshold is missed, the improvement closes without the map (Closed, evidence kept); a map nobody needs is not added. Stop and report if the measurement alone exceeds about 1 d.
3. If kept, the map is one file of at most 100 lines under `docs/agents/`. It lists only stable facts: repository name and path, a link to the root `AGENTS.md` repository map and to each local `AGENTS.md`, and a do-not-open list. No branch, commit or clean-tree fields, no copy of the root repository map, no personal data or secrets. The do-not-open list is advisory for exploration and planning only: `pf-agt-diff-reviewer` and `pf-agt-sec-reviewer` ignore it, it never lists a file just to hide it, and it does not restate paths the guards already block.
4. Freshness check: a recorded local one-line command compares four sets that must match exactly (repository names in the map, the `name` values in `modules/INDEX.json`, the directories under `modules/`, the rows of the root repository map); run at every map edit and every module add or remove. `check_docs.py --strict` stays a link check only. `modules/INDEX.json` is git-ignored, so CI cannot run this check.
5. No separate handoff template. Cross-session handoffs reuse the checkpoint format of the orchestrator role (`IMP-060`) in the plan change log; Issues keep their role. A separate template needs a re-level to L.
6. If kept, agents only use the map once pointers are added to the four roles that start from the root `AGENTS.md` and `modules/INDEX.json` (`pf-agt-code-explorer`, `pf-agt-planner`, `pf-agt-orchestrator`, `pf-agt-architect`), and to `AGENTS.md` if touched. These edits run only after `IMP-066` is merged, are published by the owner or the main session on the owner's order (`pf-agt-git` cannot stage `.agents/`), never in parallel with `IMP-059` or the `IMP-060` follow-ups, followed by `sync-agents.py` and its clean check.
7. No hook, `SessionStart` injection or guard change; a hook would be a separate intake that reads the measurement.

## Non-objectives

- No plugin install, no copied upstream files, no committed measurement script (the measurement is a one-off read-only command written in the plan), no automatic indexing engine.
- No state register that duplicates the Project or the Issues.

## Affected repositories

`pf-base` (the map and, only if kept, the role pointers) and `pf-improvements` (records).

## Dependencies and order

- Does not depend on `IMP-066`; its optional role-pointer step comes after `IMP-066` is merged. Never in parallel with `IMP-059` on `AGENTS.md` or role files.
- Rollback: revert the documentation pull request.
- Cost: none beyond the tokens of the measurement.

## Queue

Position `3g7` in `portfolio-roadmap.md`, directly after `IMP-066` (`3g6`) and before `IMP-059`; Project `Queue rank` 13. This is an owner decision: it yields to any correctness, security or cost item, and it takes no `AGENTS.md` or role-file work in parallel with `IMP-059`. The Project owns the numbers and wins on a difference. Effort about 0.5 d is inferred; stop at about 1 d.
