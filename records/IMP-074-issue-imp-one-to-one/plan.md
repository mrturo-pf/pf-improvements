# Plan: one Issue for each IMP, enforced by the validator

Date: 2026-12-30

Status: draft 2026-12-30; intake review done 2026-12-30 (product and technical, approved with conditions, applied to the brief); brief approval and gate verdicts recorded 2026-12-30; Issue 189 created 2026-12-30; Issue 189 is in Project 1 at Queue rank 18 since 2026-12-30 (read live 2026-12-31); recommendation written 2026-12-31, product gate on the recommendation approved with conditions 2026-12-31, conditions applied; technical gate approved with conditions 2026-12-31, conditions applied; verdicts and owner approval of the recommendation recorded 2026-12-31 (pf-agt-recorder); implementation not started

Level: M

Scope: Ordered steps for `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 8 and the owner decisions of 2026-12-30). Companion: `IMP-073` (registers Issue 185), reserved.

## Dependencies

- Registration pull requests of `IMP-072`, `IMP-073` and `IMP-074` touch the manifest and the roadmap: merge them one after the other and regenerate `generated/` each time. The `IMP-073` entry must carry Issue 185.
- No technical dependency on `IMP-044`. Edits to `.github`, `.agents` or `pf-base` are out of scope; if one is needed the item becomes Level L and the owner publishes it.

## Steps

- [x] 0. Owner approval and gate verdicts recorded by `pf-agt-recorder`; Issue created; Project item and Queue rank 18 set (with the shift of the later ranks); manifest, index and roadmap entry (`improvements/README.md`, "Registering a new improvement"). Done: Issue 189, manifest, index, roadmap row 6a, recorder lines, Project item and Queue rank 18 (live read 2026-12-31: Issue 189 at rank 18; roadmap rank quotes updated by PR 274).
- [x] 1. `pf-agt-planner` writes the recommendation (the checks and their place in `validate()`, the inline self-check cases, the `index.md` cross-check and its exception list, the `backlog/build.py` comparison, the exact README and AGENTS.md text). Done 2026-12-31: `recommendation.md` written by pf-agt-planner; owner decisions Q1 to Q4 recorded in it (limit 200 in the manual Project read, build.py report-only, two extra fail-closed checks, no change to `backlog/README.md`); Q5 (IMP-013 `plan_url` names a directory that does not exist) stays outside this item.
- [x] 2. Product and technical gates on the recommendation; the owner approves. Done 2026-12-31: both gates approved with conditions, conditions applied, verdicts and owner approval recorded in recommendation.md.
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
- 2026-12-31: `recommendation.md` written by pf-agt-planner; owner decisions Q1 to Q4 recorded in it (limit 200 in the manual Project read, build.py report-only, two extra fail-closed checks, no change to `backlog/README.md`); Q5 (IMP-013 `plan_url` names a directory that does not exist) stays outside this item. The planner corrected the brief counts: the manifest has 83 entries, 68 IMP and 5 with a null `issue_url` (the brief had 82, 67 and 77 because it predated the IMP-074 entry). Product and technical gates on the recommendation are pending.
- 2026-12-31: product gate on the recommendation approved with conditions (pf-agt-product-owner); the owner ordered them applied. Conditions and where each landed in `recommendation.md`: (1) a live read of Project 1 before implementation, section 8; (2) the acceptance gate needs every evidence item, a missing refreshed `build.py` run is an unverified residual, section 8; (3) the diff reviewer confirms every case of the section 4.1 and 5.4 tables and the `check_index` strictness, section 8; (4) the Project-side list counts only pf-base Issue URLs and prints other items as information only, section 6.1; (5) the registration pull requests merge in order and the IMP-073 registration carries issues/185 in the manifest and `index.md`, section 9. Q5 (IMP-013 `plan_url`) is folded into IMP-073 by owner decision and stays out of this item, section 10; IMP-017 to IMP-020 stay a named, self-expiring exception. The technical gate is pending.
- 2026-12-31: technical gate on the recommendation approved with conditions (pf-agt-tech-lead); the owner ordered them applied and accepted residual L4. Conditions and where each landed in `recommendation.md`: (C1) a row whose ID cell is recognized counts as that ID's row even with an unrecognized Issue cell (one error only); a candidate row with an unrecognized ID cell counts as no ID's row; new case for a wrong number of cells (exactly `unrecognized row` and `has no row for <ID>`), sections 5.2 and 5.4; (C2) a row candidate starts with one pipe, a space and a backtick and ends with exactly one pipe, exactly one pipe is removed from each end, otherwise `unrecognized row`; residual L4 (a mistyped row for IMP-017 to IMP-020 is skipped silently as prose, accepted by the owner 2026-12-31), section 5.2 steps 1, 2 and 7; (C3) the null-exemption test is `not (isinstance(item_id, str) and item_id in NULL_ISSUE_EXEMPT)`, section 3 code and explanation; `check_index` returns no errors of its own when `improvements` is not a list, section 5.1; new evidence item for a scratch manifest with `"id": []` and a null issue_url, section 8; (C4) the README text says the Issue title starts with the ID by convention, in the form `IMP-XXX — `, and no sentence claims that pf-base provides the template, section 7.1; (C5) `build.py` reads `improvements.json` without `die()` and prints `project-check: NOT checked (cannot read improvements.json: <reason>)`, sections 6.1 and 6.2; (C6) the note about adding `import re` was deleted, section 3. Verdict recording and owner approval are pending.
- 2026-12-31: recommendation approved by the owner; Product-review, Tech-review and Approved recorded by pf-agt-recorder in recommendation.md.
