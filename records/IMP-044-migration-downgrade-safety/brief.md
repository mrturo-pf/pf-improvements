# Brief: migration downgrade safety

Date: 2026-12-12

Status: proposed; authorization pending

Level: L

Type: data/schema

Scope: Make the downgrades of the ownership migrations safe and reconcile the `pf-db` documentation about how migrations are applied: the `downgrade` of migrations 0026 and 0027 drops the `USR_` tables and the `USER_ID` columns without a guard, against the IMP-021 guardrail that no rollback may delete users or financial records.

## Objective

Make the downgrades of the ownership migrations safe and reconcile the `pf-db` documentation about how migrations are applied: the `downgrade` of migrations 0026 and 0027 drops the `USR_` tables and the `USER_ID` columns without a guard, against the IMP-021 guardrail that no rollback may delete users or financial records.

## Non-objectives

- No new migration of the schema itself.
- No change to the applied constraints or to how Alembic revisions are numbered.

## Affected repositories

`pf-db`

## Current behavior

- **Verified in the code:** the `downgrade` of migration 0026 runs `DROP TABLE IF EXISTS` over every `USR_` table with no guard. The IMP-021 recommendation says no rollback may delete users, memberships, or financial records.
- Reported by the retrospective technical review of IMP-021 (a read-only agent; code references are in `records/IMP-021-multi-user-workspaces/plan.md` section 12). Re-verify each point in the code as the first step of the plan. The `downgrade` of migration 0027 drops the `USER_ID` columns without a guard.
- The guarded `downgrade` of migration 0030 (it aborts with an explicit message and changes nothing if duplicates exist) is the model to follow.
- Reported by the retrospective technical review of IMP-021 (a read-only agent; code references are in `records/IMP-021-multi-user-workspaces/plan.md` section 12). Re-verify each point in the code as the first step of the plan. The `pf-db` `AGENTS.md` describes how migrations are applied inconsistently (an automatic post-merge migration in CI versus a separate controlled operation) and omits `pf-svc-user` from its consumer table; the CI workflow does apply migrations on merge to `main`.

Discovered in: `records/IMP-021-multi-user-workspaces/plan.md section 12 (technical acceptance review)`.

## Constraints

- Never run a downgrade against production to validate the change; use disposable databases.
- Keep the upgrade path byte-for-byte unchanged.

## Acceptance criteria

1. The downgrades of 0026 and 0027 either refuse with an explicit message when data exists or are guarded the way 0030 is, and never delete rows silently.
2. The policy for destructive downgrades is documented in `pf-db`.
3. `AGENTS.md` and the CI documentation agree on how migrations are applied and list `pf-svc-user` as a consumer.
4. The behavior is demonstrated on a disposable PostgreSQL: a refused downgrade with data present and a clean downgrade without data.
