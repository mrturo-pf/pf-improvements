# Recommendation: contribution cap seed correction

Date: 2026-12-14

Status: approved

Product-review: approved with conditions on 2026-12-14 (section 11); the conditions are closed or waived by the owner decisions of 2026-12-18 recorded there

Tech-review: approved with conditions on 2026-12-14 (section 11); the conditions are closed or waived by the owner decisions of 2026-12-18 recorded there

Approved: 2026-12-18 by the owner (conversation)

Level: L

Scope: Production `INC_CNTRB_CAP` holds owner-confirmed, dated caps for both cap types, from one source that every `pf-db` deploy keeps, with a pull-request check that fails before a bad seed reaches production.

Related artifacts: [brief](brief.md), [plan](plan.md)

Superseded-by: none

## 1. Executive recommendation

`db/02_seed_base.sql` holds the full dated history of the `pension_health` and `unemployment` caps as one list. The base seed already runs as one transaction, so upserting that list and deleting every row outside it keeps exactly the confirmed rows atomically. The caps section leaves `db/04_seed_real.sql`. The `check` job of `pf-db` gains a second database built from `01_schema.sql`, on which it applies the base seed twice and runs a SQL assertion file; because `migrate` needs `check`, the production deploy is gated by it. One repository changes (`pf-db`). No schema, endpoint, or consumer code changes.

Rejected alternatives:

- A dedicated caps seed file: needs a new deploy step, new Make targets, and matching edits to the `pf-svc-income` and `pf-svc-reference` test helpers, which load exactly `01_schema.sql` and `02_seed_base.sql` from the `pf-db` default branch; merging `pf-db` first would leave their integration databases without caps.
- An Alembic data migration: it runs before the base seed in the same job (`deploy.yml:159-188`), whose `DELETE` would remove its rows, so the seed changes anyway and there are two sources.
- A pytest harness for the check: `pf-db` has none; a SQL assertion in the existing job is the same check with fewer parts.

No figure in the seed may come from memory or from `04_seed_real.sql`: every value is supplied by the owner with its source (section 11). Section 12 lists proposed values that are still unverified.

## 2. Current-code evidence

- `02_seed_base.sql:78-90` upserts two rows valid from 2018-01-01, open-ended, then deletes every other key; it runs on every non-docs merge to `main` (`.github/workflows/deploy.yml:100-107,181-188`), as one transaction (`02_seed_base.sql:10` `BEGIN;` and `:134` `COMMIT;`, `ON_ERROR_STOP=1` at `deploy.yml:188`).
- `04_seed_real.sql:65-76` holds four dated `pension_health` rows and no `DELETE`; it runs only when `PF_ENABLE_PRODUCTION_REAL_SEED` is `true` (`deploy.yml:190-202`), and that variable does not exist (owner-run query, 2026-12-13). `unemployment` has no dated row anywhere.
- The table has `UNIQUE (cap_type, valid_from)` and `CHECK (value_uf > 0)` only (`alembic/versions/0002_payroll_schema.py:124-131`): nothing prevents overlaps or gaps.
- `pf-svc-income` selects the row with the latest `valid_from <= payment_date` whose `valid_to` is null or `>= payment_date`, and raises `PayrollNotFoundError` when none matches (`payroll_repository_shared.py:771-790`); the import post-processing catches only `EconomicIndexNotFoundError` (`process_imported_payroll_periods.py:112-114`).
- The `check` job runs `alembic upgrade head`, `make migration-check`, and `make check` (lint plus `identifier-check`) only (`deploy.yml:88-95`); no seed is applied before production. The `01_schema.sql` path is used only by the consumer test helpers.
- Income and reference integration tests load `01_schema.sql` + `02_seed_base.sql` from `PF_DB_PATH` (`pf-svc-income/tests/helpers/income_database.py:18`, `pf-svc-reference/tests/conftest.py:132-134`); CI checks out `pf-db` with no ref (`pf-svc-common/.github/workflows/deploy-reusable.yml:247-252`). No test reads a cap value from the seed; `90.0600` appears only in stubs. Reference skips its integration tests silently when Docker or `pf-db` is missing.

## 3. Placement

`pf-db` only: `db/02_seed_base.sql` (section 4), `db/04_seed_real.sql` (caps section removed), new `db/checks/contribution_caps.sql`, `.github/workflows/deploy.yml` (`check` job: second database from `01_schema.sql`), `docs/tables.md`, `docs/ci.md`, `AGENTS.md` (CI quick reference). `pf-improvements` for the records.

## 4. Contracts

- Seed content: one `VALUES` list of `(cap_type, valid_from, valid_to, value_uf::NUMERIC(10,4))`, owner-confirmed rows only, each with a one-line source comment. Per type, ranges are contiguous and closed except the last, which is open-ended. Coverage starts at the agreed start date (see section 11, input 2). `valid_from` need not be 1 January: several caps change on 1 February.
- Statement form (user decision): either one statement (a `caps` CTE, an upsert CTE with `ON CONFLICT (cap_type, valid_from) DO UPDATE SET valid_to, value_uf`, and a `DELETE` of rows whose `(cap_type, valid_from)` is not in `caps`) or the house two-list pattern (upsert list, then a `DELETE` with a second list). Both are atomic, because the whole seed is one transaction. The single statement's only benefit is one list, so the upsert and the delete cannot drift. In the CTE, the `VALUES` literals need explicit casts: `::contribution_cap_type` on the first row and `NULL::DATE` for `valid_to`. The single statement is inferred valid PostgreSQL, not yet run; the CI check proves it.
- 2018 rows: replaced by confirmed rows back to the coverage start; removed only if no stored period precedes the coverage start, so earlier payment dates fail closed instead of using a placeholder.
- `04_seed_real.sql`: its caps section is removed; nothing else is copied from it. Its four rows are candidates for the owner to confirm, not a source.
- Public surface: `GET /reference-data/contribution-caps` keeps its shape and returns the dated rows. `docs/api.md` and Postman unchanged.

## 5. Idempotency, transactions, error matrix

| Case | Before | After |
| --- | --- | --- |
| Base seed applied again | two 2018 rows | same rows, same ids, same digest |
| Revert after the new seed | confirmed rows | two 2018 rows, old values, `valid_to IS NULL`; same ids only with a 2018-01-01 coverage start |
| Payment date inside coverage | 2018 placeholder | the confirmed row for that date |
| Payment date before coverage start | 2018 placeholder | `PayrollNotFoundError` (fail closed), unless confirmed earlier rows exist |
| Seed with a gap, overlap, or two open rows | reaches production | `check` fails; `migrate` does not run |
| Cap row added to `04_seed_real.sql` | silently ignored in production | `check` fails |

## 6. Sequencing and ownership

`pf-db` owns the seed, the check, and the docs. Lane: this item first, then `IMP-044`, `IMP-032` (both edit `04_seed_real.sql`), `IMP-049`, `IMP-047`, `IMP-034`. Consumers need no change; their suites run locally against the branch before merge (section 7), because their CI only reads `pf-db` `main`.

## 7. Test strategy

- CI check (in the `check` job, after `make migration-check`; recommended design, because consumer CI reads `pf-db` `main`): the job also builds a second database from `01_schema.sql` (schema, seed twice, check; a few seconds), since the Alembic path alone does not cover what the consumer test helpers load. Install the psql client; apply `02_seed_base.sql`; record `count(*)` (asserted `> 0` before comparing) and a NULL-safe, explicitly ordered digest, for example `md5(string_agg(t::text, ',' ORDER BY cap_type, valid_from))` or explicit `coalesce` on `valid_to`, over `id, cap_type, valid_from, valid_to, value_uf` (it includes `id`, so delete-and-reinsert is detected); apply the seed again and fail on any difference; run `db/checks/contribution_caps.sql`, which raises when a type has no rows, `valid_to < valid_from`, consecutive rows are not contiguous (`next.valid_from = valid_to + 1`), the last row of a type is closed, a type starts after the coverage start, or a spot check fails; fail if any `db/*.sql` file other than `02` mentions `INC_CNTRB_CAP` (case-insensitive search over every other file, not only `04`).
- Spot check: one date per range (not per year) per type, so one-month January ranges are exercised; expected values are typed from the cited source, never copied from the seed; evaluated with the selection rule of `payroll_repository_shared.py:775-786`. `docs/tables.md` states that a yearly update changes both the seed and the check file. Debt: the selection rule is copied into SQL; if `pf-svc-income` changes it (for example the `payment_date` versus accrued-month question), the copy drifts silently. Owner to be set (section 11).
- Proof requirements, recorded once in the plan as evidence: (a) the state from the current `main` seed followed by the branch seed equals the confirmed table; (b) a second run gives an identical digest, which includes `id`; (c) the branch seed followed by the `main` seed gives back the two 2018 rows with `valid_to IS NULL` and the old values; (d) mutated seeds fail: gap, overlap, two open rows, duplicate key, closed last row, start after the coverage start, and a cap in another seed file.
- Consumers: `pf-svc-income` and `pf-svc-reference` full suites with `PF_DB_PATH` on the branch checkout, Docker on, zero skipped integration tests.
- AC4 (form is a user decision; one-time evidence recommended): synthetic payslips computed through the real `pf-svc-income` code path against a branch-seeded database, one per year 2024, 2025, 2026 including one January payment date, matched to a hand computation from the confirmed values; recorded in the plan.

## 8. Documentation sync

`pf-db/docs/tables.md` (`INC_CNTRB_CAP`: one source, confirmed rows and sources, placeholder text removed, and the rule that a yearly update changes both the seed and the check file); `pf-db/docs/ci.md` and `pf-db/AGENTS.md` (PR CI applies the base seed on a second database and checks caps). Checked, no change needed: `pf-svc-income/docs/database.md`, `pf-svc-income/docs/api.md`, Postman.

## 9. Rollout, observability, rollback

1. [OP] Owner inputs (section 11).
2. [OP] Before snapshot: an ignored local script under `scripts/neon/` built on the existing Neon script base, read-only at session level whatever the role is (`BEGIN READ ONLY` or `default_transaction_read_only=on`), recording the connecting role, the cap rows, a cap digest, and stored payment months before 2024 as counts by year-month only. Sanitized result in the plan.
3. `pf-db` pull request with the check proven against mutated seeds and the rollback proven locally (new seed, then the `main` seed, equals the before rows apart from `id`).
4. Consumer suites and AC4 evidence against the branch.
5. [OP] Restore point recorded in the plan without identifiers: operator, method, retention, and who removes it. It is read only from a child branch and never used to reset the production database unless the owner explicitly accepts losing later writes. Later snapshot sessions are read-only at session level too.
6. [OP] Merge, watch the run by SHA, then the after snapshot: rows equal the confirmed table.
7. [OP] After the next `pf-db` merge that runs `migrate` (docs-only merges skip it), the snapshot again: digest unchanged.
8. [OP] Affected stored periods identified by year-month and count; owner decision recorded; a recompute, if chosen, is a separate Level L item.

Rollback: revert the `pf-db` pull request; the next deploy's old `DELETE` and upsert restore the two 2018 rows with the old values and `valid_to IS NULL`. Ids are restored exactly only with a 2018-01-01 coverage start, because the new seed updates the 2018 rows in place. With a 2024-01-01 start the 2018 rows are deleted and a revert re-creates them with new ids and the same values; this is harmless because no foreign key references `INC_CNTRB_CAP.id` (`01_schema.sql:278-285`). Anything beyond the seed rows is recovered by reading the restore point from a child branch (step 5), never by resetting production. No service redeploy. A rollback restores the known-wrong figures; it is a correctness regression, not data loss.

## 10. Cost

No infrastructure change. Seconds added to the existing `check` job. One temporary restore point, deleted after the acceptance window. Engineering: a `pf-db` pull request whenever an official cap changes (owner: `IMP-051`). Cheaper options rejected: a manual production edit (overwritten on the next deploy) and the seed without the check (a bad seed is still first seen in production).

## 11. Gate findings, decisions, and remaining approvals

### Gate findings (2026-12-14; no approval is recorded here)

Product owner: APPROVED WITH CONDITIONS. Tech lead: APPROVED WITH CONDITIONS. No disagreement between them.

Blocking conditions:

1. Values verified against primary documents, each with its source (issuing body, document identifier, publication date); section 12 is a proposal only.
2. Coverage start decided and the brief's AC2 aligned.
3. A named operator and date, restore-point method, retention, and remover.
4. AC4 form decided and the brief's AC4 aligned.
5. The proofs of section 7 (a to d), including the second database built from `01_schema.sql` in the `check` job.
6. If the 2024-01-01 start is chosen, trace before merge how a missing-cap `PayrollNotFoundError` surfaces during an import.

Follow-ups:

- January 2027 behaviour needs an owner and a date before the first January 2027 payslip: an open-ended last row applies a stale value silently, a closed last row fails closed. This is a user decision.
- Make `Database migration validation` a required status check if it is not one (unverified).
- Record as debt, each with an owner: the copied selection rule; an exclusion constraint on cap ranges (schema, `btree_gist`); `04_seed_real.sql` apparently failing on `USER_ID`, which belongs to `IMP-032`/`IMP-044`.

AC3 (the seed is kept by later deploys) can be shown by "Re-run all jobs" on the merge run or by the next non-docs `pf-db` merge; there is no `workflow_dispatch`, and a docs-only merge skips `migrate`.

The technical reviewer recommends the 2018-01-01 coverage start because it adds no new missing-cap failures, but it needs the 2018-2023 values verified. The decision stays with the user.

### Decision and approvals

Decision (proposed): dated caps in the base seed with an atomic replace, the caps removed from `04_seed_real.sql`, and a seed check in pull-request CI.

Open user decisions:

1. Coverage start. Proposed 2018-01-01 (no stored period loses its cap); alternative 2024-01-01, where earlier dates fail closed after the 2018 rows are removed (needs the pre-2024 count).
2. Statement form: single statement versus the house two-list pattern.
3. AC4 form: one-time evidence (recommended, through the real `pf-svc-income` code path including one January payment date) or a durable `pf-svc-income` acceptance test (it would duplicate `pf-db` values in income, and income CI reads `pf-db` `main`).
4. January 2027 behaviour: open-ended versus closed last row.
5. AC3 method: "Re-run all jobs" on the merge run or the next non-docs `pf-db` merge.
6. Follow-up owners, including the yearly cap update (`IMP-051`), the debt items above, and a recompute of stored results if chosen.

Owner statement of 2026-12-18 (conversation; the owner wrote the approval, not an agent): the values of section 12 are approved, which closes blocking condition 1 for the values. No agent and no PF tool checked any of them against the cited documents (no network); the rows marked * are still the ones the external assistant did not read in the primary resolution. This statement does not approve the recommendation, the brief, the AC4 form, or any operator step; those remain open (list above).

Owner decisions of 2026-12-18 (conversation, taken as the assistant's recommendations): (1) coverage start 2018-01-01; (2) the house two-list pattern for the statement form; (4) a closed last row, so January 2027 fails closed until a 2027 row is added before the first January 2027 payslip. Still open: 3 (AC4 form), 5 (operator, date, restore-point method, retention, remover), 6 (follow-up owners). The closed last row needs an owner and a date for the 2027 row (see the follow-up on January 2027 behaviour).

Further owner decisions of 2026-12-18 (conversation, taken as the assistant's recommendations; they close decisions 3 and 4's follow-up and waive part of condition 3):

- AC4 form (decision 3): the reduced form. The real `pf-svc-income` repository query for the cap in force on a payment date, run on the branch-seeded database for ten dates and both cap types, with expected values typed by hand from the approved table. Done on 2026-12-18 (recorded in the `pf-db` pull request 55): January 2024, 2025 and 2026 and the other dates gave the expected caps, 2027-01-15 failed closed for both types, and the `pf-svc-income` (695 tests) and `pf-svc-reference` (303 tests) suites passed with the branch schema and seed. A full synthetic payslip through the compute use case was not done.
- Production restore point (condition 3 and rollout step 5): waived for this change. Reasons: the only data change is `INC_CNTRB_CAP` (two rows on 2026-12-13); no foreign key references it and no other repository reads it (searched, not exhaustive); the rollback (revert the pull request, next deploy restores the two 2018 rows with their ids and old values) was exercised locally; a snapshot does not protect against a wrong value. Kept instead: a read-only read of the cap table before the merge and after the run (steps 2 and 6), ordered by the owner for the merge date, and watching the merge run by its SHA. Residual risk: a production row not seen since 2026-12-13 would be deleted by the seed without a snapshot to recover it; the read before the merge is the check for that.
- January 2027 row (follow-up): the owner adds it. Reminders proposed: 2027-01-05 (check the publication), 2027-01-12 (deadline for the `pf-db` pull request, which changes the seed and the expected list of the check together), and 2027-02-10 (the February resolution can replace the January figure). The reminders are not created yet. Until the row exists, a payment date in 2027 fails closed.

Still open: the owner's approval of the recommendation and the `Approved:` line of the brief; the merge date and the order for the read-only reads; the follow-up owners of the debt items.

Approved: the owner approved the recommendation with the decisions above on 2026-12-18 (conversation). This records the owner's statement; no agent approved it.

Out of scope: `pf-svc-income` cap selection, endpoints, product CLI, `PF_ENABLE_PRODUCTION_REAL_SEED`, recompute.

Risks and unverified: a wrong confirmed value is a wrong money figure (mitigated by a source per row, spot checks restated from the source, and the AC4 hand computation); the PR check may expose unrelated base-seed failures, since PR CI has never applied the seed; how an import request surfaces a missing-cap `PayrollNotFoundError` end to end was not traced; the single-statement form (if chosen) has not been run; the Neon plan limits for a restore point and whether the configured role is read-only are unverified; readers of `INC_CNTRB_CAP` outside `pf-svc-income` were not found by search, which does not prove none exist.

Open domain question (for the gates and the owner, outside this item's scope): official resolutions apply the cap by accrued remuneration month, while `pf-svc-income` selects it by `payment_date`. A payslip for one month paid in the next month would use the next month's cap. Whether this is a real discrepancy for the owner's payslips was not traced; if it is, it is a separate improvement.

## 12. Proposed values (UNVERIFIED, supplied by an external AI assistant; not checked by any PF agent)

Unit: UF. Public regulatory figures from the Superintendencia de Pensiones (resolutions cited by identifier). Status per row is as the assistant reported it. Rows marked * were not read in the primary resolution by the assistant: the value was taken from an official press release or from a later resolution that cites it. The owner must open each cited document before any value enters the seed. The four 2024-2026 `pension_health` rows match the candidate rows already in `04_seed_real.sql`; the `unemployment` rows have no counterpart in the repository. No 2027 value was found (not published as of 2026-12-14); a 2027 row cannot be added yet.

`pension_health` (pension and health share one cap in every year listed):

| From | To | UF | Source (identifier) |
| --- | --- | --- | --- |
| 2018-01-01 | 2018-12-31 | 78.3 | Res. Ex. 0028 (2018-01-05) |
| 2019-01-01 | 2019-01-31 | 79.3 | Res. Ex. 45 (2019-01-08), quoted in Res. 0321 * |
| 2019-02-01 | 2019-12-31 | 79.2 | Res. 0321 (2019-02-12), via press release * |
| 2020-01-01 | 2020-12-31 | 80.2 | Res. Ex. 10 and 0441, via press releases * |
| 2021-01-01 | 2021-01-31 | 81.7 | Res. 3 (2021-01-08) |
| 2021-02-01 | 2021-12-31 | 81.6 | Res. 8, via press release and Res. Ex. 285 (Ministry of Labour) * |
| 2022-01-01 | 2022-12-31 | 81.6 | Res. 3 and 12, via press releases * |
| 2023-01-01 | 2023-12-31 | 81.6 | press releases 2023-01-06 and 2023-02-07; Res. Ex. 43 (2024-01-10) * |
| 2024-01-01 | 2024-12-31 | 84.3 | press releases 2024; Res. Ex. 48 (2025-01-09) * |
| 2025-01-01 | 2025-12-31 | 87.8 | press release 2025-01-10; Res. Ex. 27 (2026-01-09) * |
| 2026-01-01 | 2026-01-31 | 89.9 | Res. Ex. 27 (2026-01-09) |
| 2026-02-01 | open | 90.0 | Res. Ex. 237 (2026-02-10) |

`unemployment` (the cap does not vary by contract type; rates do):

| From | To | UF | Source (identifier) |
| --- | --- | --- | --- |
| 2018-01-01 | 2018-12-31 | 117.5 | Res. Ex. 0029 (2018-01-05) |
| 2019-01-01 | 2019-01-31 | 119 | Res. Ex. 46 (2019-01-08), quoted in Res. 0322 * |
| 2019-02-01 | 2019-12-31 | 118.9 | Res. 0322, via press release and Res. Ex. 0440 * |
| 2020-01-01 | 2020-01-31 | 120.3 | Res. Ex. 011 (2020-01-10), quoted in Res. Ex. 0440 * |
| 2020-02-01 | 2020-12-31 | 120.4 | Res. Ex. 0440 (2020-02-07) |
| 2021-01-01 | 2021-01-31 | 122.7 | Res. 2 (2021-01-08) |
| 2021-02-01 | 2021-12-31 | 122.6 | Res. 7, via press release and Res. Ex. 285 (Ministry of Labour) * |
| 2022-01-01 | 2022-12-31 | 122.6 | press releases 2022; Res. Ex. 11 (2022-02-09) |
| 2023-01-01 | 2023-12-31 | 122.6 | press releases 2023 * |
| 2024-01-01 | 2024-12-31 | 126.6 | press releases 2024; Res. Ex. 47 (2025-01-09) * |
| 2025-01-01 | 2025-01-31 | 131.8 | press release 2025-01-10; Res. Ex. 253 * |
| 2025-02-01 | 2025-12-31 | 131.9 | Res. Ex. 253 (2025-02-07) |
| 2026-01-01 | 2026-01-31 | 135.1 | Res. Ex. 26 (2026-01-09), quoted in Res. Ex. 236 * |
| 2026-02-01 | open | 135.2 | Res. Ex. 236 (2026-02-10) |

Notes from the assistant, to be checked by the owner: the January figure is provisional and February's replaces it when the INE definitive index differs; the cap rises only when the index variation is positive, which froze both caps from February 2021 through 2023; a typographical error in one 2023 resolution prints "81,6%" instead of 81.6 UF.
