# Brief: income per-user uniqueness

Date: 2026-12-11

Status: proposed; authorization pending

Level: L

Type: data/schema

Scope: make the natural-key uniqueness of user-owned income entities per user instead of
global, and stop revealing that a name or id exists in another account.

## Objective

Two users can each own an employer with the same name and a template with the same
external id. A conflict is reported only within the caller's own data.

## Non-objectives

- No change to workspace sharing; income stays individually owned.
- No change to `INC_PAYROLL` uniqueness, which is already per user through its employer.
- No physical deletion or ownership transfer.
- No new product-facing CLI commands.

## Affected repositories

`pf-db` (migration and schema reference), `pf-svc-income` (behavior, errors, tests,
`docs/api.md`), and `pf-postman` if a duplicate case is documented.

## Current behavior

See [`investigation.md`](investigation.md).

Added 2026-12-12: Reported by the retrospective technical review of IMP-021 (a read-only agent; see `records/IMP-021-multi-user-workspaces/plan.md` section 12). Income's summary reads (`INC_MV_PAY_SUMMARY`) filter by period id only and are believed safe because the ids come from already-owned periods; that is inferred, not proven by a test.

## Constraints

- Schema changes belong to `pf-db`; apply the migration and validate it before the
  consuming service relies on it.
- The migration must be safe on populated production data: no data loss, no long locks,
  and a reversible path. Existing rows are already unique, so the new per-user
  constraints are satisfied by construction.
- Constraint and index names must follow the `pf-db` identifier policy, and
  `db/01_schema.sql` must be updated with the migration.
- Behavior changes follow the `pf-svc-income` test policy: failing tests first, 100%
  coverage, real-PostgreSQL tests for the cross-user cases.

## Acceptance criteria

1. `INC_EMPLOYER` is unique on `(USER_ID, name)` and `INC_PAY_PDF_TEMPLATE` is unique on
   `(USER_ID, template_id)`; the global uniques are removed.
2. User A and user B can each create an employer with the same name and a template with
   the same `template_id`, and each only sees their own.
3. A duplicate within the same user is rejected with a stable, documented error.
4. No response differs depending on whether a conflicting value exists in another user's
   data (no existence disclosure), covered by a cross-user test.
5. Imports and template lookups resolve names and ids only within the caller's data.
6. `pf-db` migration, schema reference, `docs/tables.md`, income `docs/api.md`, and any
   affected Postman request are updated in the same change set.
7. The migration is applied before the income release that depends on it, with a
   documented rollback.
8. A test proves that income summary reads cannot return another user's rows, so the inferred safety of the period-id filter is demonstrated.
