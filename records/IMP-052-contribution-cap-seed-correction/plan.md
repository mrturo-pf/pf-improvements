# Plan: contribution cap seed correction

Date: 2026-12-13

Status: in progress (the recommendation and the brief were approved by the owner on 2026-12-18; the seed and the check are in the `pf-db` pull request 55; the merge and the production apply are pending)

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

- [ ] [OP] Owner confirms the official values per year, with the source, and whether periods before 2024 exist.
- [ ] `pf-reader`: list the `pf-svc-income` tests that depend on the seeded caps (dates before 2024, assertions on 90.06 or 135.09) and confirm how `pf-svc-reference` tests use the base seed.
- [ ] Write the recommendation; run the product and technical gates.
- [ ] [OP] Read-only "before" query and a Neon restore point, with a named operator.
- [ ] `pf-db`: dated caps in the base seed, the `DELETE` limited to rows outside the list, the caps removed from `04_seed_real.sql`, the CI check, and `docs/tables.md`, in one pull request.
- [ ] Run the `pf-svc-income` and `pf-svc-reference` suites against the `pf-db` branch; fix fixtures in a separate `pf-svc-income` pull request only if needed.
- [ ] [OP] Merge `pf-db`, watch the run, run the "after" query, and repeat it after the next `pf-db` merge.
- [ ] [OP] Read-only identification of the affected stored periods (counts by year-month only); record the owner's decision; open a separate Level L improvement if a recompute is chosen.
- [ ] Publish sanitized evidence and update the coordination Issue.

## Follow-ups

- Recompute of stored results, if the owner chooses it (separate improvement, with a backup and before and after evidence).
- An owner for the yearly cap update; likely `IMP-051`.

## Change log

- 2026-12-13: created after the intake review. Product review: worth doing now, Level L. Technical review: approved with conditions as an intake shape; four blocking conditions (confirmed values, the CI check in the same pull request, income and reference suites green against the branch, a restore point and a "before" query with a named operator). Approval is recorded by the owner.
