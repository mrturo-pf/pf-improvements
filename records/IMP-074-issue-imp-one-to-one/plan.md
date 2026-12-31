# Plan: one Issue for each IMP, enforced by the validator

Date: 2026-12-30

Status: draft 2026-12-30; intake review done 2026-12-30 (product and technical, approved with conditions, applied to the brief); brief approval and gate verdicts recorded 2026-12-30; Issue 189 created 2026-12-30; Project item and Queue rank 18 pending; not started

Level: M

Scope: Ordered steps for `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 8 and the owner decisions of 2026-12-30). Companion: `IMP-073` (registers Issue 185), reserved.

## Dependencies

- Registration pull requests of `IMP-072`, `IMP-073` and `IMP-074` touch the manifest and the roadmap: merge them one after the other and regenerate `generated/` each time. The `IMP-073` entry must carry Issue 185.
- No technical dependency on `IMP-044`. Edits to `.github`, `.agents` or `pf-base` are out of scope; if one is needed the item becomes Level L and the owner publishes it.

## Steps

- [ ] 0. Owner approval and gate verdicts recorded by `pf-agt-recorder`; Issue created; Project item and Queue rank 18 set (with the shift of the later ranks); manifest, index and roadmap entry (`improvements/README.md`, "Registering a new improvement"). Done: Issue 189, manifest, index, roadmap row 6a, recorder lines (approval and both verdicts recorded 2026-12-30). Pending: Project item and Queue rank 18 with the shift of the later ranks.
- [ ] 1. `pf-agt-planner` writes the recommendation (the checks and their place in `validate()`, the inline self-check cases, the `index.md` cross-check and its exception list, the `backlog/build.py` comparison, the exact README and AGENTS.md text).
- [ ] 2. Product and technical gates on the recommendation; the owner approves.
- [ ] 3. `pf-agt-coder`: the validator checks (criteria 1 to 4) and the inline self-check (criterion 6).
- [ ] 4. `pf-agt-coder`: the `index.md` cross-check and the correction of the `IMP-022` and `IMP-023` rows (criterion 7).
- [ ] 5. `pf-agt-coder`: the `backlog/build.py` comparison and its failed-refresh message (criterion 8a).
- [ ] 6. `pf-agt-coder`: README rule text, `workflow.md` link, one line in `improvements/AGENTS.md` (criteria 5 and 8b).
- [ ] 7. Evidence: the real manifest passes, `--write-generated` leaves `generated/` clean, a deliberately broken manifest fails with exit code 1 and the expected messages; language and links checks pass.
- [ ] 8. `pf-agt-diff-reviewer` on the diff; the owner publishes the pull request through `pf-agt-git`.
- [ ] 9. Follow-ups outside this item: registering `IMP-017` to `IMP-020` (owner decides); `IMP-073` for Issue 185.

## Change log

- 2026-12-30: drafted from the owner request after finding that Issue 185 had no IMP.
- 2026-12-30: product intake review (approve with conditions) and technical intake review (approved with conditions) applied to the brief; owner decisions recorded (exempt `IMP-012` to `IMP-016`, validator enforces, two separate IMPs, `IMP-074` first and right after `IMP-044`, HIST entries need an Issue, `index.md` cross-check in scope, inline self-check, `backlog/build.py` comparison now).
- 2026-12-30: brief approved by the owner (version 3); registration package prepared.
- 2026-12-30: approval and intake verdicts recorded by pf-agt-recorder in the brief.
