# Brief: migration downgrade safety

Date: 2026-12-12

Status: proposed

Level: L

Type: data/schema

Scope: Make the downgrades of the ownership migrations safe and reconcile the `pf-db` documentation about how migrations are applied: the `downgrade` of migrations 0026 and 0027 drops the `USR_` tables and the `USER_ID` columns without a guard, against the IMP-021 guardrail that no rollback may delete users or financial records. Amendment 1 (2026-12-28) adds the failing `04_seed_real.sql`, a disposable-PostgreSQL downgrade check in pull-request CI, the reviewed set 0026-0029, documentation rewritten to the GitHub Actions to Neon path, and `pf-svc-user` in both `AGENTS.md` files. Amendment 2 (2026-12-28) adds the gate conditions: scratch-database safety, whole-module AST check, seed scoping, owner steps and the wider documentation scope.

Related artifacts: [recommendation](recommendation.md), [plan](plan.md)

Approved:

Superseded-by: none

## Objective

Make the downgrades of the ownership migrations safe and reconcile the `pf-db` documentation about how migrations are applied: the `downgrade` of migrations 0026 and 0027 drops the `USR_` tables and the `USER_ID` columns without a guard, against the IMP-021 guardrail that no rollback may delete users or financial records.

## Non-objectives

- No new migration of the schema itself.
- No change to the applied constraints or to how Alembic revisions are numbered.
- Amendment 1 (2026-12-28): no data-preserving downgrade; ordering and a protected environment stay in `IMP-049`; removing repeated validation stays in `IMP-047`; removing real employers and the real template stays in `IMP-032`.

## Affected repositories

`pf-db`. Amendment 1 (2026-12-28): `pf-db`, `pf-base` (one row of the root `AGENTS.md`) and `pf-improvements`.

## Current behavior

Verified on 2026-12-28 (paths in `modules/pf-db`; this replaces the earlier "re-verify" lines):

- The `downgrade` of 0026 runs `DROP TABLE IF EXISTS` over six `USR_*` tables with no guard (`alembic/versions/0026_user_identity_workspace_schema.py:207-210`). The IMP-021 recommendation says no rollback may delete users, memberships, or financial records.
- The `downgrade` of 0027 drops the index, the foreign key and `"USER_ID"` on 11 tables with no guard (`0027_income_user_ownership_expand.py:58-68`).
- The `downgrade` of 0028 (`:61-66`) and 0029 (`:31-45`) destroys nothing. The `downgrade` of 0030 refuses with an explicit exception (`0030_invitation_pending_uniqueness.py:42-67`, documented at `docs/migrations.md:167-174`); it is the model to follow.
- `alembic/env.py:73` opens one transaction per command, so a refusal at 0027 inside `alembic downgrade 0025` is inferred to roll back 0030 to 0028 too; the check must assert the revision is still 0030.
- `db/04_seed_real.sql` inserts without `"USER_ID"` (lines about 9, 43, 69, 142, 167, 212) although the column is NOT NULL since 0028, has two unscoped `DELETE`s (about `:37-38` and `:237-239`), and `make seed-real` lacks `ON_ERROR_STOP` (`Makefile:183-186`).
- The `migrate` job (`.github/workflows/deploy.yml:111-213`) runs `alembic upgrade head` against Neon on push to `main` and `needs: check`. The dormant step `Seed real data (production)` (`:201-213`) is gated by the repository variable `PF_ENABLE_PRODUCTION_REAL_SEED`.
- Documentation still describing a Cloud Run Job or "no automatic deployment": `AGENTS.md:44-48,56,69-70,217,225,234-236`, `docs/ci.md:12,95-149,283-342`, `docs/migrations.md:11,347-351,537-567`, `Makefile:148`. `pf-svc-user` is missing from `AGENTS.md:101-113` and from the root `AGENTS.md` ownership row.
- `pf-svc-user` `tests/conftest.py:27-62` imports 0026 and 0030 with a stub `alembic` exposing only `op.execute` and calls `upgrade()` only; 0026 must keep its module imports to `from alembic import op`, and `upgrade()` must not change.

Discovered in: `records/IMP-021-multi-user-workspaces/plan.md section 12 (technical acceptance review)`.

## Constraints

- Never run a downgrade against production to validate the change; use disposable databases.
- Keep the upgrade path byte-for-byte unchanged.
- Amendment 1 (2026-12-28): the seed FILE never inserts users (the Make recipe `seed-real` inserts the synthetic local owner before the seed; production has no seed step); no write to another user's rows; no real values in tests; the checks are loopback-only; `pf-agt-coder` does not run `make downgrade-check` or `make seed-real-check` (CI and the owner only).
- Amendment 2 (2026-12-28, gate conditions): each acceptance script creates a uniquely named scratch database with `CREATE DATABASE` (never `DROP DATABASE IF EXISTS` first; do not copy `scripts/check_contribution_caps.sh:20`) and on exit drops only the database it created. It builds and exports `DATABASE_URL` and the psql target explicitly and never inherits them (`Makefile:13-16` exports `.env`; `alembic/env.py:20` loads `.env`); it unsets or rejects `PGSERVICE` and `PGHOSTADDR`; it refuses unless the effective host of both connections is `localhost`, `127.0.0.1` or `::1`; before the first destructive command it asserts server-side that `current_database()` equals the scratch name; it fails, never skips, when `psql`, `alembic` or the server is missing. The new CI steps stay in the `check` job and never receive any `secrets.*` (`check` uses none; only `migrate` reads the migration secret).
- Amendment 2: the seed change is limited to owner scoping, `ON_ERROR_STOP` and atomicity; any content change (`VALUES` literals, employers, template) is an `IMP-032` item.

## Acceptance criteria

Original criteria (2026-12-12), kept for history; the table below supersedes them as of Amendment 1:

1. The downgrades of 0026 and 0027 either refuse with an explicit message when data exists or are guarded the way 0030 is, and never delete rows silently.
2. The policy for destructive downgrades is documented in `pf-db`.
3. `AGENTS.md` and the CI documentation agree on how migrations are applied and list `pf-svc-user` as a consumer.
4. The behavior is demonstrated on a disposable PostgreSQL: a refused downgrade with data present and a clean downgrade without data.

## Amendment 1 (2026-12-28)

### Owner decisions (2026-12-28)

1. `IMP-044` is authorized at Project Queue rank 17 (owner-stated 2026-12-28, Project not read; verify in O1); approval is pending and the owner records `Approved:` themselves.
2. The real production migration path is the GitHub Actions `migrate` job to Neon.
3. The 0026 and 0027 downgrades refuse when data exists; no data-preserving path.
4. The disposable-PostgreSQL downgrade check belongs to `IMP-044` (amending `IMP-049` and `IMP-047` where needed).
5. The `04_seed_real.sql` `USER_ID` failure belongs to `IMP-044` (amending `IMP-032` where needed).
6. The dormant production real-seed step is removed; `pf-agt-coder` does not run the two new checks; C5 (root `AGENTS.md` row adding `pf-svc-user`) is part of this item.

### Acceptance criteria (EARS)

| # | Criterion | Verify |
| --- | --- | --- |
| 1 | When a downgrade below 0027 runs and any of the 11 tables has a non-null `"USER_ID"`, the system shall exit non-zero with a message naming 0027 and saying "no rows were changed", change no row, and leave the revision unchanged. Digests before and after cover all 11 owned tables and the six `USR_*` tables, with non-zero row counts before; invitation fixtures have no duplicates. | `tests/acceptance/downgrade_guards.sh` in `check` |
| 2 | When a downgrade below 0026 runs and any `USR_*` table has a row, the system shall exit non-zero with a message naming 0026 and saying "no rows were changed". After BOTH refusals the revision, read through a fresh connection, is still 0030 (the assertion stays permanently: it catches a future `transaction_per_migration` or `autocommit_block`). | same script |
| 3 | When no such rows exist, both downgrades shall reach 0025 (per `alembic current`) and `alembic upgrade head` shall then reach 0030. | same script |
| 4 | The whole module of each of 0026-0030 shall be unchanged except the body of `downgrade()`: imports, `revision`/`down_revision`, `_TABLES`/`_OWNED_TABLES`, `upgrade()` and every helper. | `python3 -I` snippet of plan step C2 (parses the working file and `git -C modules/pf-db show origin/main:<file>` after a fetch with `ast`, blanks the body of `downgrade()` in both, compares `ast.dump`); output recorded in the plan evidence |
| 5 | When `04_seed_real.sql` runs at head with an existing owner under `psql --single-transaction`, it shall load with non-zero owner row counts per owned table; a re-run shall change no row; other users' rows (including a row matching the health-plan `DELETE` predicate and a template with fields owned by a second synthetic user) shall be unchanged; a missing or unknown owner shall exit non-zero with an explicit message before any write (both exit code and message asserted). | `tests/acceptance/seed_real_owner.sh` in `check` |
| 6 | A non-docs pull request to `main` shall run criteria 1-3 and 5 inside `Database migration validation`. | `rg` on `deploy.yml`; required-check status owner-checked |
| 7 | The `pf-db` docs shall describe only the GitHub Actions `migrate` path to Neon and the downgrade policy, and list `pf-svc-user`. | `rg` checks in the plan |
| 8 | The root `AGENTS.md` schema ownership row shall list `pf-svc-user`. | `rg` |
| 9 | After merge the production `migrate` run shall succeed with the revision still 0030. | owner-checked |
| 10 | No workflow shall reference the production real seed. | `rg -n '04_seed_real\|PF_ENABLE_PRODUCTION_REAL_SEED\|Seed real data' .github` in `modules/pf-db` finds nothing |

## Amendment 2 (2026-12-28, gate conditions)

Incorporates the blocking conditions of the product-owner and tech-lead recommendation gates (gate conditions applied, 2026-12-28; verdicts are inputs and the review fields stay pending until the owner records them). No approval or review verdict is recorded here; `Approved:` stays empty.

- Scratch-database safety, assertions, whole-module AST check and criterion 10: see Constraints and the table above.
- Seed design: `ON CONFLICT ... DO UPDATE WHERE` clauses (`04_seed_real.sql` about `:129`, `:223`) and the `NOT EXISTS` predicates (about `:13-18`, `57-63`, `150-155`, `192-198`) are scoped to the owner; the script runs under `psql --single-transaction` with every refusal before any write. `psql` treats `:'var'` inside `DO $$...$$` as literal text and `\quit` exits 0, so the refusal is built to exit non-zero and the check asserts exit code and message. `VALUES` literals stay unchanged (the finance reviewer confirms).
- Pre-merge owner reads, recorded in sanitized form before the merge (unverified until recorded): the Neon revision is 0030; `PF_ENABLE_PRODUCTION_REAL_SEED` is absent or false; Issue 83 is at Project rank 17 (owner-stated 2026-12-28, Project not read; verify in O1); `Database migration validation` is a required check.
- Owner step after merge: delete the repository variable `PF_ENABLE_PRODUCTION_REAL_SEED` if it exists, so reverting the PR cannot re-arm the old step.
- Documentation scope (C4) grows: `docs/ci.md:14-93` (old test job, Python 3.12, `alembic check`, `docker run`), `:147`, `:209-254` (`alembic downgrade -1` "connect directly", a `pf-db-rollback` job); `docs/migrations.md:400,412` ("every migration reversible", "critical for production safety") and `:560-578`; `README.md:20-21`; `AGENTS.md:216-217,225` and the "separate controlled operation" sentence in the Workflow section. Every `alembic downgrade` or `make rollback` mention in `AGENTS.md`, `README.md` and `docs` is reviewed by hand as local or disposable only. The `pf-db` `AGENTS.md` consumer row takes the `pf-svc-user` database variable name from its source (`PF_SVC_USER_DATABASE_URL` is read at `modules/pf-svc-user/src/user_service/database.py:16`, verified 2026-12-28).
- Residuals recorded at acceptance: the collision refusal (a seeded employer name or template id owned by another user) is covered by review only, because a test would put real employer names in an artifact; `IMP-032` adds a collision test with synthetic names. The job names `Database migration validation` and `Apply migrations & seed database` and branch protection are unchanged. `IMP-047` accepts the `migrate needs: check` coupling until its rewiring.
- Owner decision (F2, open; plan step O1b, needed before implementation): either add `downgrade-check`, `seed-real-check` and `seed-real` to `MAKE_BLOCKED` in the coder guard (owner-applied; `.claude/hooks/coder_guard.py:107`, a guard file) or accept the text-only residual that `pf-agt-coder` does not run them (a program started by `make` is a documented gap).
- Root `AGENTS.md` is not a guard path (`.claude/hooks/hook_shell.py:34-38`, `git_guard.py:146`), so `pf-agt-coder` writes C5 and `pf-agt-git` can publish it.
- V1 records the passed count with zero skipped; any skip fails V1 (`pf-svc-user` `tests/conftest.py:89-91` swallows a schema-load failure).
- Stop rules: see the plan.
