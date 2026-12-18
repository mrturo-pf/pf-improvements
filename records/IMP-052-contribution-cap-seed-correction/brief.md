# Brief: contribution cap seed correction

Date: 2026-12-13

Status: approved by the owner on 2026-12-18 (conversation); registered after the intake review of 2026-12-13 (product review and technical review)

Level: L

Type: data/schema

Scope: Make production hold the correct dated public contribution caps, and make sure the next deploy does not undo them.

Approved: 2026-12-18 by the owner (conversation)

## Objective

Production `INC_CNTRB_CAP` holds the owner-confirmed, dated caps for pension and health and for unemployment, each payment date uses the cap in force on that date, and a deploy of the base seed keeps those rows instead of replacing them.

## Non-objectives

- A financial rules registry (`IMP-051`, a reserved ID not yet registered: its intake proposal is pending the owner). It records the caps only after this item is resolved.
- Removing the owner's real employment data from the public repository (`IMP-032`).
- Enabling `PF_ENABLE_PRODUCTION_REAL_SEED`, an owner-specific seed contract, or editing the production table by hand as a permanent fix.
- Any change to how `pf-svc-income` selects or applies a cap, any new endpoint, and any product-facing CLI.
- Recomputing already stored payslip results. This item only identifies the affected periods and records the owner's decision; a recompute, if chosen, is a separate Level L improvement.

## Affected repositories

`pf-db` (owner: seeds, the CI check, and `docs/tables.md`). `pf-svc-income` and `pf-svc-reference` only if their tests depend on the seeded caps. `pf-improvements` for the records.

## Current behavior

- **Verified in production (owner-run read-only query, 2026-12-13):** `INC_CNTRB_CAP` holds exactly two rows, `pension_health` at 90.0600 UF and `unemployment` at 135.0900 UF, both valid from 2018-01-01 with no end date. The repository variable `PF_ENABLE_PRODUCTION_REAL_SEED` does not exist in `pf-db`.
- **Verified in the code:** `db/02_seed_base.sql` upserts those two rows and then deletes every other `INC_CNTRB_CAP` row (`02_seed_base.sql:78-90`); the `pf-db` deploy workflow applies it on every merge to `main` and applies `db/04_seed_real.sql` only when that variable is `true` (`.github/workflows/deploy.yml:181-202`). `04_seed_real.sql:66-72` holds dated `pension_health` caps for 2024 to 2026 that differ from 90.06 UF; unemployment is not time-versioned in either seed. `pf-svc-income` selects the row with the latest `valid_from` that covers the payment date and fails closed when none matches (`payroll_repository_shared.py:775-790`).
- **Documented provisional:** `modules/pf-db/docs/tables.md:458` calls the 2018 rows "placeholder, superseded by real historical tiers".
- **Effect (illustrative, not measured):** every period, including 2024 to 2026, is computed with 90.06 UF, so for earners above the cap the capped base is higher than the real seed says and the computed pension and health contribution is roughly 1 UF per month too high in 2024.
- **Not verified:** the official values (no network); the owner confirms them with the Superintendencia de Pensiones. Whether stored periods earlier than 2024 exist.

## Constraints

- Every `pf-db` merge applies the base seed to production, so the fix is a reviewed seed change, never a manual edit.
- No schema change is expected; the table already allows several dated rows per type.
- Caps are public regulatory values. Copy nothing else from `04_seed_real.sql`, and keep production figures, payslip amounts, and identifiers out of this repository; evidence is cap values, counts, and year-month only.
- No new infrastructure or paid tooling.

## Acceptance criteria

1. A read-only query on production lists dated pension and health caps and dated unemployment caps that match the owner-confirmed official values for each year; the owner checks them against the cited source.
2. The unemployment cap has dated rows covering at least 2024 to 2026, and the 2018 rows are closed or replaced with confirmed values.
3. After the next merge to `pf-db` `main`, the same query returns the same rows: the deploy deleted none.
4. A payslip computed for one payment date in each of 2024, 2025, and 2026, with synthetic data, uses that year's cap and matches a hand computation from the confirmed values.
5. The owner's decision on stored results is recorded, with the affected periods identified by year-month and count only.
6. A `pf-db` CI check applies the base seed twice and fails on overlapping or missing coverage, more or fewer than one open-ended row per type, a changed row count on the second run, or a cap in `04_seed_real.sql`.
7. The rollback is written (revert the `pf-db` pull request) and a restore point and a "before" query exist before the merge, with a named operator.

Discovered in: the intake review of `IMP-051` (financial rules registry), 2026-12-13.
