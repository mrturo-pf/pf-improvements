# Plan: register the pf-svc-income runtime role finding (Issue 185) as its own improvement

Date: 2026-12-31

Status: registered 2026-12-31 (manifest, index, roadmap row 6b; registration pull request merged 2026-12-31, PR 276); `pf-base` Issue 185 exists and is in Project 1 at Queue rank 22 (Status Planned); product round 1 and technical round 1 approved with conditions 2026-12-31, all applied; brief version 3 approved by the owner 2026-12-31 and the verdicts recorded by pf-agt-recorder; Issue title edited and comment posted 2026-12-31; local es.json texts added and build.py run; the Project fields (owner action) pending; destroy step of version 1 pending (owner reminder 2027-01-06); implementation not applicable, registration only

Level: S (the destroy step is excluded: owner-run, irreversible, not an agent action; see the Level line of `brief.md`)

Scope: Ordered steps for `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 6 and the owner decisions of 2026-12-30 and 2026-12-31); `records/IMP-074-issue-imp-one-to-one` (the rule that requires this item); `records/IMP-044-migration-downgrade-safety/plan.md` (role finding resolution). `pf-svc-income` and `pf-db` are references only; no change happens in them.

## Dependencies

- Any open `pf-improvements` pull request that touches `improvements.json`, `generated/`, `index.md` or `portfolio-roadmap.md` merges one at a time with the registration of this item; `generated/` is regenerated each time. The `IMP-013` `plan_url` fix is its own commit; it survives on `main` only if the pull request is not squash-merged.
- The `IMP-074` implementation needs this entry (Issue 185 in the manifest and in `index.md`) to pass its own check; either merge order works if the entry, the row and the records land in the same pull request.

## Steps

- [x] 0. Registration: manifest entry, `index.md` row, roadmap row `6b` and note, records `brief.md` and `plan.md` (`improvements/README.md`, "Registering a new improvement"). Issue 185 already exists and is in the Project at Queue rank 22. Done 2026-12-31: manifest entry, index row, roadmap row 6b and note, records; brief approval and verdicts recorded by pf-agt-recorder. The registration pull request merged 2026-12-31 (PR 276).
- [x] 1. `IMP-013` `plan_url` fix as its own commit (criterion 3). Done 2026-12-31: commit 9a245ab on branch docs/register-imp-073-payroll-runtime-role-finding (not pushed yet when written).
- [x] 2. Owner order: Issue 185 title edit through `pf-agt-git` (criterion 2): read and record the old title word for word as the rollback value (no at sign, at most 256 characters), edit only the title, read it again; one comment linking the brief with ID, level and type. Done 2026-12-31: old title recorded below, new title read back, one comment posted; the body and comments were not compared (only the title flag was used).
- [x] 3. Local `backlog/es.json` texts for `IMP-073` (untracked) and the recorded output of `python3 backlog/build.py` (criterion 2b). Done 2026-12-31: texts for IMP-072, IMP-073 and IMP-074 added to the local es.json; the build failed before for all three and exits 0 now.
- [ ] 4. Owner action: the Project 1 fields of Issue 185 (criterion 5): Improvement ID `IMP-073`, Slug `payroll-runtime-role-finding`, Owner `pf-svc-income`, Affected repositories `pf-svc-income, pf-db, pf-improvements`, Canonical plan (the plan URL), Last verified `2026-12-31`, Priority, Size `S`, Work type `security`, Blocking scope `none`. Status Planned and Queue rank 22 are already set. Done: pending.
- [ ] 5. Closure (owner-driven, from 2027-01-06): follow the owner runbook below, report the date, state and call result; then, on the owner's command, close Issue 185 and set the Project Status to Released through the allowed forms; update this plan and the manifest `next_action`. `Released` is never set before the owner reports the destroy date.

## Owner runbook for the destroy step (no values, no resource names)

1. Read which secret version the serving revision of `pf-svc-income` and any revision kept for rollback use, by version name only. Stop if any of them pins version 1.
2. List the versions with their state only. Expected: version 1 disabled, version 2 enabled.
3. Confirm there are no secret-access or database-authentication errors in the `pf-svc-income` logs since 2026-12-30.
4. Destroy only version 1 (the owner).
5. Read the state back and record it exactly as read. If delayed destruction is configured it may show as scheduled (unverified).
6. Make one read call through the gateway and expect 200.
7. Report the date, the state as read and the call result. The record then says "owner-reported, not agent-verified".

## Evidence

- Registration: pull request 276 merged 2026-12-31 (two commits: 9a245ab, 3830be1; merge commit 953efb9).
- Old title of Issue 185 (rollback value): `pf-svc-income production secret used the database owner role instead of pf_payroll_app`. New title read back: `IMP-073 — pf-svc-income production secret used the database owner role instead of pf_payroll_app`.
- `python3 backlog/build.py` output (es.json lacked IMP-072, IMP-073 and IMP-074 before: `es.json lacks titulo/resumen for: IMP-074, IMP-072, IMP-073`; exit 0 after adding them): `refresh: project-export.json updated from GitHub` and `OK: 31 items, 16 edges, 23 rank edges, 16 isolated`.
- Destroy report: pending (owner).

## Change log

- 2026-12-31: drafted from the owner request of 2026-12-30; product round 1 and technical round 1 approved with conditions and applied to the brief (owner decisions: keep Level S with the destroy step excluded, Queue rank 22 with the accepted tie with Issue 167, the `IMP-013` `plan_url` fix included); registration package prepared.
- 2026-12-31: brief approved by the owner (version 3) and the verdicts recorded by pf-agt-recorder; IMP-013 plan_url fix committed (9a245ab); stale status wording corrected after the diff review.
- 2026-12-31: registration pull request 276 merged; Issue 185 title edited by pf-agt-git on the owner command (still open, Status Planned, Queue rank 22) and one comment posted; local es.json texts for IMP-072, IMP-073 and IMP-074 added and `python3 backlog/build.py` exits 0; steps 2 and 3 done; steps 4 and 5 pending (owner).
