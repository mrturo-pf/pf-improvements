# Brief: migration downgrade safety

Date: 2026-12-12

Status: accepted with conditions 2026-12-29 (technical and product acceptance gates); follow-up steps FU2, FU3 and FU5 of the plan open (FU1 and FU4 done; FU5c MERGED AND DEPLOYED (revision seen Ready; traffic split not read) 2026-12-30, before FU5a, FU5b, FU5d by owner decision); not released (pf-db PR 61, 62; pf-svc-user PR 42; pf-base PR 171, 172, 173; pf-improvements PR 253, 254, 255, 257, 258); criteria 1 to 10 evidenced (see "Acceptance marks" below); the three owner items are resolved (see the plan Evidence section); the release decision and the Project Status Released are the owner's and are not recorded

Level: L

Type: data/schema

Scope: Make the downgrades of the ownership migrations safe and reconcile the `pf-db` documentation about how migrations are applied: the `downgrade` of migrations 0026 and 0027 drops the `USR_` tables and the `USER_ID` columns without a guard, against the IMP-021 guardrail that no rollback may delete users or financial records. Amendment 1 (2026-12-28) adds the failing `04_seed_real.sql`, a disposable-PostgreSQL downgrade check in pull-request CI, the reviewed set 0026-0029, documentation rewritten to the GitHub Actions to Neon path, and `pf-svc-user` in both `AGENTS.md` files. Amendment 2 (2026-12-28) adds the gate conditions: scratch-database safety, whole-module AST check, seed scoping, owner steps and the wider documentation scope. Amendment 3 (2026-12-28, technical gate conditions) fixes the seed re-run digest definition, the V1/V2 zero-skip proof, the C3 `USER_ID` done-check, the upgrade-path wording and the C4 list.

Related artifacts: [recommendation](recommendation.md), [plan](plan.md)

Approved: 2026-12-28 by the owner (conversation)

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
- Keep the upgrade path AST-identical outside the `downgrade()` body (Amendment 3, 2026-12-28; replaces "byte-for-byte").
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

1. `IMP-044` is authorized at Project Queue rank 17 (owner-stated 2026-12-28, Project not read at that time; read 2026-12-29: rank 17, see the plan Evidence); `Approved:` was recorded by the owner on 2026-12-28 (conversation).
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
| 5 | When `04_seed_real.sql` runs at head with an existing owner under `psql --single-transaction`, it shall load with non-zero owner row counts per owned table; a re-run shall leave a digest over business columns unchanged, excluding `created_at`, `updated_at` and the surrogate `id` of `INC_PAY_PDF_TEMPLATE_FIELD` (template fields keyed by `(template_id, pdf_label_pattern, concept_id, confidence)`; Amendment 3, 2026-12-28); other users' rows (including a row matching the health-plan `DELETE` predicate and a template with fields owned by a second synthetic user) shall be unchanged, the second user's rows byte-equal, ids included; a missing or unknown owner shall exit non-zero with an explicit message before any write (both exit code and message asserted). | `tests/acceptance/seed_real_owner.sh` in `check` |
| 6 | A non-docs pull request to `main` shall run criteria 1-3 and 5 inside `Database migration validation`. | `rg` on `deploy.yml`; required-check status owner-checked |
| 7 | The `pf-db` docs shall describe only the GitHub Actions `migrate` path to Neon and the downgrade policy, and list `pf-svc-user`. | `rg` checks in the plan |
| 8 | The root `AGENTS.md` schema ownership row shall list `pf-svc-user`. | `rg` |
| 9 | After merge the production `migrate` run shall succeed with the revision still 0030. | owner-checked |
| 10 | No workflow shall reference the production real seed. | `rg -n '04_seed_real\|PF_ENABLE_PRODUCTION_REAL_SEED\|Seed real data' .github` in `modules/pf-db` finds nothing |

## Amendment 2 (2026-12-28, gate conditions)

Incorporates the blocking conditions of the product-owner and tech-lead recommendation gates (gate conditions applied, 2026-12-28; the verdicts are inputs to the owner's approval). The Product-review and Tech-review lines are recorded as inputs to the owner's approval (2026-12-28) and `Approved:` is recorded by the owner (2026-12-28, conversation).

- Scratch-database safety, assertions, whole-module AST check and criterion 10: see Constraints and the table above.
- Seed design: `ON CONFLICT ... DO UPDATE WHERE` clauses (`04_seed_real.sql` about `:129`, `:223`) and the `NOT EXISTS` predicates (about `:13-18`, `57-63`, `150-155`, `192-198`) are scoped to the owner; the script runs under `psql --single-transaction` with every refusal before any write. `psql` treats `:'var'` inside `DO $$...$$` as literal text and `\quit` exits 0, so the refusal is built to exit non-zero and the check asserts exit code and message. `VALUES` literals stay unchanged (the finance reviewer confirms).
- Pre-merge owner reads, recorded in sanitized form before the merge (unverified until recorded): the Neon revision is 0030; `PF_ENABLE_PRODUCTION_REAL_SEED` is absent or false; Issue 83 is at Project rank 17 (owner-stated 2026-12-28, Project not read at that time; read 2026-12-29: rank 17, see the plan Evidence); `Database migration validation` is a required check.
- Owner step after merge: delete the repository variable `PF_ENABLE_PRODUCTION_REAL_SEED` if it exists, so reverting the PR cannot re-arm the old step.
- Documentation scope (C4) grows: `docs/ci.md:14-93` (old test job, Python 3.12, `alembic check`, `docker run`), `:147`, `:209-254` (`alembic downgrade -1` "connect directly", a `pf-db-rollback` job); `docs/migrations.md:400,412` ("every migration reversible", "critical for production safety") and `:560-578`; `README.md:20-21`; `AGENTS.md:216-217,225` and the "separate controlled operation" sentence in the Workflow section. Every `alembic downgrade` or `make rollback` mention in `AGENTS.md`, `README.md` and `docs` is reviewed by hand as local or disposable only. The `pf-db` `AGENTS.md` consumer row takes the `pf-svc-user` database variable name from its source (`PF_SVC_USER_DATABASE_URL` is read at `modules/pf-svc-user/src/user_service/database.py:16`, verified 2026-12-28).
- Residuals recorded at acceptance: the collision refusal (a seeded employer name or template id owned by another user) is covered by review only, because a test would put real employer names in an artifact; `IMP-032` adds a collision test with synthetic names. The job names `Database migration validation` and `Apply migrations & seed database` and branch protection are unchanged. `IMP-047` accepts the `migrate needs: check` coupling until its rewiring.
- Owner decision (F2, open; plan step O1b, needed before implementation): either add `downgrade-check`, `seed-real-check` and `seed-real` to `MAKE_BLOCKED` in the coder guard (owner-applied; `.claude/hooks/coder_guard.py:107`, a guard file) or accept the text-only residual that `pf-agt-coder` does not run them (a program started by `make` is a documented gap).
- Root `AGENTS.md` is not a guard path (by name: `HOOK_PATHS`, `hooks_problem`, `check_push`, `names_problem`; line numbers drift; formerly `.claude/hooks/hook_shell.py:34-38`, `git_guard.py:146`), so `pf-agt-coder` writes C5 and `pf-agt-git` can publish it.
- V1 records the passed count with zero skipped; any skip fails V1 (`pf-svc-user` `tests/conftest.py:89-91` swallows a schema-load failure).
- Stop rules: see the plan.

## Amendment 3 (2026-12-28, technical gate conditions)

Incorporates the conditions of the 2026-12-28 technical review. The Product-review and Tech-review lines are recorded as inputs to the owner's approval (2026-12-28) and `Approved:` is recorded by the owner (2026-12-28, conversation).

1. BLOCKING before T1, criterion 5 (table above): "a re-run shall change no row" is false, because `04_seed_real.sql:229` sets `updated_at = NOW()` and the template-field `DELETE` + `INSERT` (about `:237-247`) gives `INC_PAY_PDF_TEMPLATE_FIELD` new `BIGSERIAL` ids. The criterion is now a digest over business columns excluding `created_at`, `updated_at` and that surrogate `id`; template fields are keyed by `(template_id, pdf_label_pattern, concept_id, confidence)`; the second synthetic user's rows stay byte-equal, ids included. The same wording applies to the recommendation matrix row and the plan T1 done-check.
2. BLOCKING V1 and V2: run with `PF_SVC_USER_DATABASE_URL` unset (`pf-svc-user` `tests/conftest.py:77-79` skips the migration replay when it is set, so zero skipped would not detect it) and record the pytest header "disposable PostgreSQL started for integration tests" (`conftest.py:96`) with the passed count and zero skipped.
3. BLOCKING C3: the `USER_ID` done-check covers only the six owned-table inserts (`04_seed_real.sql` lines about 9, 43, 69, 142, 167, 212). `INC_COMP_PROV` stays global. `INC_PAY_PDF_TEMPLATE_FIELD` has no `USER_ID`; its `DELETE` and `INSERT` are scoped through the owner's template. The `rg` done-check wording is fixed accordingly (plan C3).
4. Constraints: the upgrade path is "AST-identical outside the `downgrade()` body", not byte-for-byte.
5. C4 list adds `AGENTS.md:194` (`make rollback` to verify a downgrade) and `:224` (claims `alembic check` runs; CI runs `make migration-check`, `deploy.yml:92`), `docs/development.md:75,151` and `docs/migrations.md:199,432,533`.
6. New text cites the guard functions by name (`git_guard.py` `HOOK_PATHS`, `hooks_problem`, `check_push`, `names_problem`), not by line; the line numbers quoted earlier in these records drift with uncommitted `pf-base` work and the names win. C5 is written on a branch cut from a clean `pf-base` `main`.
7. T1 negative cases: the owner is the default runner unless the `pf-agt-tester` guard is confirmed to allow `psql` and `alembic` against a local server (same pattern as V2).
8. Note: the 0027 guard iterates `_OWNED_TABLES` instead of hard-coding the 11 names.
9. Non-blocking follow-up, out of scope: `make rollback` (`Makefile:154-156`) runs `alembic downgrade -1` against whatever `.env` provides, with no loopback guard. Proposed to `IMP-049`; no `IMP-049` file is edited here.

Product gate conditions of 2026-12-28 (`pf-agt-product-owner`, APPROVED WITH CONDITIONS, an input to the owner's approval, recorded in the recommendation's Product-review line): see "Product gate conditions (2026-12-28)" in the recommendation.

## Acceptance marks (2026-12-29)

Each criterion is marked against the plan Evidence section; "met" means evidenced there, nothing is claimed beyond it.

- [x] 1 met: `downgrade_guards.sh` full run PASS (0027 downgrade refused, exit 1, message names 0027, digests over the 11 owned tables and the six `USR_*` tables unchanged, non-zero counts before); `Database migration validation` green on the `main` run.
- [x] 2 met: same run, 0026 downgrade refused; revision still 0030 on a fresh connection after both refusals.
- [x] 3 met: same run, the clean path reached 0025 and `upgrade head` reached 0030.
- [x] 4 met, with a deviation: the AST comparison used `pf-db` commit `79eaa72` (`main` before the squash merge), not a fetched `origin/main`, and the assistant ran it, not the owner; `OK` for 0026-0030 with `downgrade()` bodies blanked; the diff `79eaa72` to `a3ef75e` touches only 0026 and 0027.
- [x] 5 met: `seed_real_owner.sh` PASS (non-zero owner rows per owned table, re-run digest unchanged, second user byte-equal, missing, empty and unknown owner exit 3 with nothing written).
- [x] 6 met: `downgrade-check` and `seed-real-check` are steps of the `Database migration validation` job in `deploy.yml` at `a3ef75e` (lines 114 and 123, read 2026-12-29); the job ran success on the `main` run; it is a required check (from the O1 read of 2026-12-29). The per-job result of the PR runs was not read (workflow-level success only).
- [x] 7 met: `docs/ci.md` holds the only Cloud Run Job sentence (it says this workflow uses none) and `pf-svc-user` is in the `AGENTS.md` rows (`rg`, 2026-12-29); `pf-agt-diff-reviewer` READY. The `fix forward|downgrade` check of plan C4 was not re-run.
- [x] 8 met: `pf-base` PR 173 merged; the root `AGENTS.md` schema ownership row lists `pf-svc-user`.
- [x] 9 met: run 52442411365, head SHA `a3ef75e`, job `Apply migrations & seed database` success; Neon revision 0030 read through the auditor wrapper, route owner-confirmed as production (the time of day of the read is not recorded, which does not matter: the `migrate` job also ran `make migration-check` against Neon at head 0030 in the same run, `deploy.yml` migrate job and `Makefile` `migration-check`).
- [x] 10 met: `rg -n '04_seed_real|PF_ENABLE_PRODUCTION_REAL_SEED|Seed real data' .github` finds nothing at `a3ef75e` (read 2026-12-29); the repository variable does not exist.
