# Plan: contribution cap seed correction

Date: 2026-12-13

Status: validated (deployed 2026-12-18 by the `pf-db` pull request 55 and read back from production; the decision on a recompute of stored periods is pending)

Level: L (a money figure, a seed that writes production data on every merge, more than one repository possible)

Effort estimate: 0.5 to 1 day for the seed, the check, and the evidence; the owner's time to confirm the official values is the largest unknown. A recompute is not included.

## Dependencies

- Blocked by: the owner-confirmed official values per year, and whether stored periods earlier than 2024 exist.
- Blocks: `IMP-051` (a reserved ID not yet registered; the registry records the caps after this item is resolved).
- `pf-db` lane, never in parallel: this item first, then `IMP-044`, `IMP-032`, `IMP-049`, `IMP-047`, `IMP-034`. It goes before `IMP-032` because both edit `04_seed_real.sql`.
- No dependency on `IMP-049`: no schema change, so no migration ordering applies.
- Queue rank "2b": after the `IMP-029` design and `IMP-042` pair, before `IMP-044`. It touches only `pf-db` (and possibly test fixtures elsewhere), so it can run alongside orders 1 and 2.

## Recommended shape (intake, to be confirmed by the recommendation)

- Seed, not migration: the base seed runs on every deploy, so a one-time data migration would be overwritten.
- `02_seed_base.sql` holds the full dated history of both cap types and keeps running on every deploy for this table; its `DELETE` keeps only rows that are not in that list.
- Close or replace the 2018 rows with confirmed values, and remove the caps section from `04_seed_real.sql` so there is one source.
- A `pf-db` CI step after `alembic upgrade head`: apply the base seed twice and assert no overlap, exactly one open-ended row per type, continuous coverage from 2024-01-01, an unchanged row count on the second run, and no cap in `04_seed_real.sql`. Today PR CI never runs a seed, so a broken seed is first seen in production (intake observation of `pf-tech-lead`, `pf-db/.github/workflows/deploy.yml:88-95`, to be re-verified in the recommendation).
- No change to `pf-svc-income` cap selection. Its integration tests load the `pf-db` seed from the default branch (intake observation: `pf-svc-income/tests/helpers/income_database.py:18` and `pf-svc-common/.github/workflows/deploy-reusable.yml:247-251`, to be re-verified), so run the `pf-svc-income` and `pf-svc-reference` suites against the `pf-db` branch before merging.

## Slices

- [x] [OP] Owner confirms the values per year: the section 12 values were approved by the owner on 2026-12-18 (conversation; not verified by any agent against the resolutions). Whether periods before 2024 exist was not determined; the coverage start 2018-01-01 makes it unnecessary for the seed.
- [x] `pf-reader`: the `pf-svc-income` and `pf-svc-reference` test dependencies on the seeded caps were answered at intake (no DB-backed income test reads a cap value; reference tests load the base seed but never read caps).
- [x] Write the recommendation; run the product and technical gates (2026-12-14); owner approval of the brief and the recommendation on 2026-12-18.
- [x] [OP] Read-only "before" query (2026-12-18). The restore point was waived by the owner (recommendation, section 11).
- [x] `pf-db`: dated caps in the base seed, the `DELETE` limited to rows outside the list, the caps removed from `04_seed_real.sql`, the CI check, and the docs, in one pull request (`pf-db` pull request 55, merged 2026-12-18).
- [x] Run the `pf-svc-income` (695 tests) and `pf-svc-reference` (303 tests) suites against the `pf-db` branch with a disposable PostgreSQL 16, none skipped; no fixture change was needed. AC4 in its reduced form (the real cap query for ten payment dates).
- [x] [OP] Merge `pf-db`, watch the run, run the "after" query (2026-12-18, below).
- [x] [OP] Repeat the read-only query after a second `migrate` run (2026-12-18, by re-running all jobs of the merge run, as the recommendation allows because `pf-db` has no `workflow_dispatch`): 26 rows, same ranges, values and ids (the digest equals the one computed from the first read).
- [x] [OP] Read-only identification of the stored periods (counts by year and month only, 2026-12-18; results below). The owner's decision on a recompute is still pending; a separate Level L improvement is needed if a recompute is chosen.
- [x] Publish sanitized evidence (below). The coordination Issue (`pf-base` #113) was updated on 2026-12-18 with the next action, the recommendation link and the cleared blocker.

## Progress and evidence (2026-12-18)

- Before (read-only, production branch): `INC_CNTRB_CAP` held exactly two rows, `pension_health` 90.0600 UF and `unemployment` 135.0900 UF, both valid from 2018-01-01 and open. No foreign key and no view referenced the table. Migration head `0030`. The connection used the database owner role (not a read-only role); only `SELECT` statements ran.
- Merge and run: `pf-db` pull request 55 merged; the `CI / Deploy migrations to Neon` run on the merge commit succeeded (validation, migration to head, base seed; the production real seed step was skipped, as expected).
- After (read-only): 26 rows, 12 `pension_health` and 14 `unemployment`; values, dates and closed ranges equal the approved table (compared by eye, not by a tool); the last range of each type closes on 2026-12-31 (90.0000 and 135.2000 UF); the two 2018 rows kept their ids and now end on 2018-12-31 (78.3000 and 117.5000 UF); the other rows have new ids.
- A payment date after 2026-12-31 fails closed until the 2027 row is added (owner, reminders 2027-01-05, 2027-01-12 and 2027-02-10).
- Second run (2026-12-18, owner-authorized re-run of the merge run's jobs): succeeded; the read-only read gave 26 rows, no open range, the two 2018 rows still with their ids, and a digest over id, type, dates and value equal to the digest of the first read. This closes the repeat read (step 7), in the form of a re-run rather than a later merge.
- Stored periods (read-only counts, no amounts): 25 payroll periods, one per accrual month from 2024-11 to 2026-11 (2 in 2024, 12 in 2025, 11 in 2026), with payment dates from 2024-11-28; none is before 2024, so the 2018 coverage start caused no new missing-cap failure. Each of the 25 has persisted pension, health and unemployment items. Not determined: whether those items were computed by the service (using the cap) or imported as declared, and whether the taxable income of any period exceeds the cap (amounts were not read).
- Size of the old error by year, from the owner-approved values against the old placeholder (90.06 UF pension and health, 135.09 UF unemployment): 2024 pension and health 84.3 and unemployment 126.6 (old values higher by 5.76 and 8.49 UF); 2025 pension and health 87.8 and unemployment 131.8 or 131.9 (higher by 2.26 and about 3.2 UF); 2026 pension and health 89.9 or 90.0 (higher by 0.16 or 0.06 UF) and unemployment 135.1 or 135.2 (the old value is lower by 0.01 or 0.11 UF). So only the 14 periods of 2024-11 to 2025-12 can differ materially, and only if the income exceeds the cap; the 11 periods of 2026 differ negligibly.
- Not verified: the deployed `pf-svc-income` computing a real payslip with the new caps (the reduced AC4 ran on a disposable database); the effect on the stored amounts (not computed).

## Follow-ups

- Recompute of stored results, if the owner chooses it (separate improvement, with a backup and before and after evidence).
- An owner for the yearly cap update; likely `IMP-051`.
- The `04_seed_real.sql` `USER_ID` debt (recommendation section 11) is owned by `IMP-044`, by owner decision of 2026-12-28, not `IMP-032`.

## Change log

- 2026-12-13: created after the intake review. Product review: worth doing now, Level L. Technical review: approved with conditions as an intake shape; four blocking conditions (confirmed values, the CI check in the same pull request, income and reference suites green against the branch, a restore point and a "before" query with a named operator). Approval is recorded by the owner.
- 2026-12-18: owner approved the brief and the recommendation; the seed and the check merged in `pf-db` pull request 55 and were applied to production; evidence recorded above.
- 2026-12-28: The `04_seed_real.sql` `USER_ID` debt (recommendation section 11) is owned by `IMP-044` by owner decision, not `IMP-032`.
