# Brief: verification runbooks for the checks that can pass without proving anything

Date: 2026-12-23

Status: approved 2026-12-23 (brief), proposed by the owner's order (conversation); both intake gates passed 2026-12-23; registered 2026-12-23, Issue [#155](https://github.com/mrturo-pf/pf-base/issues/155); not started

Level: M (documentation and, at most, one read-only check; no hook, guard, adapter or code). Re-level to L if any step needs a skill adapter, `sync-agents.py`, a hook or a change under `.claude/`.

Scope: Write short, repeatable verification runbooks for the checks that `docs/agents/verification-discipline.md` says can be green while proving nothing (items 3 and 9: tests that skip silently, a run that executed zero requests and exited successfully, a counter that ignores failed assertions). Each runbook follows five stages: launch, doctor, drive, evidence, cleanup. Whether a runbook should later become an agent skill is decided by the pilot, not by this brief.

Default candidate for the owner's choice in plan step 2: a run that executes zero requests and exits successfully (the Postman or newman style check, item 9). Related artifacts: `docs/agents/verification-discipline.md` (items 3, 9), `.agents/roles/pf-agt-diff-reviewer.md`, `records/IMP-066-brief-rigor-gates` (verify-command rules), `records/IMP-064-security-evidence-scripts` (evidence format). Upstream idea (read, not copied): `Decepticon` `.agents/skills/verify-ci-aggregate` and its test `tests/ci/test_ci_aggregate.py`, which run the real aggregation block against fixtures that must fail.

Product-review: approved with conditions (pf-agt-product-owner, 2026-12-23; conditions applied)

Tech-review: approved with conditions (pf-agt-tech-lead, 2026-12-23; conditions applied)

Architect: not required

Approved: 2026-12-23 by the owner (conversation: "Apruebo el brief de IMP-068"): the brief as written, with the conditions of both gates applied. Project `Queue rank` 14 ordered by the owner the same day

Superseded-by: none

Type: process

## Problem

Several rules in `verification-discipline.md` say "make sure the check can fail", but no step states how to prove it for a given check. A required check that cannot fail, or that skips when its dependency is missing, gives a green result nobody should trust. Today each reviewer re-derives the proof, or does not.

## Objectives and acceptance criteria

1. WHEN the investigation step ends THE SYSTEM SHALL have a list, in the plan, of the required checks (only those listed in each local `AGENTS.md` and in `verification-discipline.md`; investigation capped at about 0.5 d, within the item's 1 d stop; `gcp-scheduler-runner` is external and excluded, the `postman/` checkout of `pf-postman` is in scope) that could pass without proving anything, with one line of evidence each (silent skip, zero executed, ignored failure). verify: the list is in `plan.md` before step 3; owner-checked for completeness.
2. WHEN a candidate is chosen THE SYSTEM SHALL have one runbook for it under `docs/agents/` in `pf-base` (at most 60 lines), in five stages: launch (how to start with no side effects), doctor (what must be true first), drive (the fixtures, including at least one that must fail), evidence (what is kept, aggregated and sanitized), cleanup (what is removed, nothing shared touched). verify: `python3 modules/pf-svc-common/scripts/check_docs.py --root . --strict` passes and `grep -cE '^## (Launch|Doctor|Drive|Evidence|Cleanup)$' <runbook>` returns 5 for each runbook.
3. WHEN the runbook is followed THE SYSTEM SHALL show the planted failing fixture failing and the clean fixture passing, on the exact tree. The failing fixture lives inside the runbook text or a scratch directory, never in a CI-run path and never as a committed failing test. The owner or the main session follows the runbook; `pf-agt-tester` may do so only if the command fits its hook; reviewers never run it. verify: owner-checked; the counts go in the plan change log.
4. WHEN a runbook's drive stage runs THE SYSTEM SHALL need no live endpoint. verify: owner-checked. The drive stage runs offline: an empty or stubbed collection, or a local stub the runbook starts and stops; a check that needs a live endpoint is out of scope. Local, read-only, no `gh`, `gcloud`, `psql`, network or deploy in any runbook (the verify-command rules of `IMP-066`). Reviewers read runbooks and never run them.
5. (verify: owner-checked) WHEN the pilot ends THE SYSTEM SHALL record whether a skill form would have added anything the Markdown runbook lacks (discovery by the agent, argument passing). A skill is a new intake (Level L), never part of this item.
6. Validation: `check_docs.py --strict`; the hook suite if any file under `.claude/` or `.agents/` is touched (it should not be); `pf-agt-diff-reviewer` on the diff.

## Non-objectives

- No `.claude/skills/` directory, no skill adapter, no `sync-agents.py` change, no hook (a skill is a separate Level L intake that reads the pilot).
- No new required check and no CI change; a runbook documents how to verify an existing check.
- No rewrite of `verification-discipline.md`; at most one link to the new runbook.
- No copied upstream text.

## Cut-line

If a step needs a file under `.claude/`, `.agents/roles/`, `sync-agents.py` or a workflow file, stop and open a new intake. If the investigation finds no check worth a runbook, close the item with the list as evidence.

## Affected repositories

`pf-base` (the runbook; `pf-agt-coder` can write under `docs/agents/`, `pf-agt-git` publishes it) and `pf-improvements` (records). The investigation reads the required checks of every repository and changes none.

## Dependencies and order

- Does not depend on `IMP-064` to start; if `IMP-064` is merged first, reuse its evidence-handoff rules (counts only, never values).
- Never in parallel with `IMP-066` on `pf-agt-diff-reviewer` if the runbook is referenced from that role; the first version references nothing from roles.
- Rollback: revert the documentation pull request. Cost: none; effort about 0.5 d (inferred), stop at about 1 d.

## Queue

Proposed position `3g8` in `portfolio-roadmap.md`, directly after `IMP-067` and before `IMP-059`; Project `Queue rank` 14 (proposed at intake; set in the Project at the owner's order of 2026-12-23). It yields to any correctness, security or cost item. `IMP-059` and every later item moved down by one (Project `Queue rank` 15 and up), set in the Project at the owner's order of 2026-12-23. The position is the intake proposal; the Project wins on a difference.
