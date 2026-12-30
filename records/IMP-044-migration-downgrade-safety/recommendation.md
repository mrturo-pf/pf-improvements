# Recommendation: migration downgrade safety

Date: 2026-12-28

Status: accepted with conditions 2026-12-29 (technical and product acceptance gates); follow-up steps FU2, FU3 and FU5 of the plan open (FU1 and FU4 done; FU5c MERGED AND DEPLOYED (revision seen Ready; traffic split not read) 2026-12-30, before FU5a, FU5b, FU5d by owner decision); not released (pf-db PR 61, 62; pf-svc-user PR 42; pf-base PR 171, 172, 173; pf-improvements PR 253, 254, 255, 257, 258); the three owner items are resolved (see the plan Evidence section); the release decision and the Project Status Released are the owner's and are not recorded

Level: L

Scope: Refuse the `0026` and `0027` downgrades when they would destroy data, prove the refusal and the clean path on a disposable PostgreSQL in the pull-request `check` job of `pf-db`, make `db/04_seed_real.sql` owner-aware and checked, remove the dormant production real-seed step, and rewrite the `pf-db` documentation to the real migration path (GitHub Actions `migrate` job to Neon).

Related artifacts: [brief](brief.md), [plan](plan.md)

Product-review: APPROVED WITH CONDITIONS (2026-12-28, pf-agt-product-owner; input to the owner's approval); conditions: O1 reads and F2 before T1, stop rules, V1/V2 zero skipped, IMP-032 collision follow-up; see Product gate conditions section

Tech-review: APPROVED WITH CONDITIONS (2026-12-28, pf-agt-tech-lead; input to the owner's approval); conditions 1-3 and follow-ups applied as Amendment 3 (brief, recommendation, plan)

Approved: 2026-12-28 by the owner (conversation)

Superseded-by: none

## 1. Executive recommendation

Option 1 (recommended): refusing guards, two acceptance scripts in the existing PR `check` job, an owner-aware real seed, and docs rewritten to the real path. One repository carries the code (`pf-db`); `pf-base` changes one ownership row (C5).

1. **Guards.** Before any DDL, a `DO $$ ... RAISE EXCEPTION $$` block in the style of `0030`.
   - `0027` refuses when any of its 11 tables has a row with a NON-NULL `"USER_ID"`. It counts non-null values, not rows: after the `0029` downgrade `INC_PAY_CONCEPT` has the column with NULLs.
   - `0026` refuses when any `USR_*` table has a row.
   - The message names the revision and the count and says no rows were changed. With no data the existing DDL runs unchanged. `upgrade()` and the `_create_*` helpers stay AST-identical (Amendment 3). Reviewed set: `0026` to `0029` (`0028` and `0029` are documented as non-destructive; `0030` is the reference).
2. **Checks** in `modules/pf-db/tests/acceptance/` (first use of the folder; agent-protected):
   - `downgrade_guards.sh`: synthetic income data is refused, the revision is still `0030`, row digests are unchanged; `USR_`-only data is refused at `0026`; with no data the downgrade reaches `0025` and `upgrade head` succeeds again.
   - `seed_real_owner.sh`: with the owner variable set, the seed loads with `ON_ERROR_STOP`, a second run leaves the business-column digest unchanged (definition in Amendment 3), and a second synthetic user's rows are unchanged; with the variable missing or naming no existing user, the seed refuses explicitly before any write.
   - Scratch-database safety (Amendment 2, gate conditions), for BOTH scripts: each creates a uniquely named database with `CREATE DATABASE`, never `DROP DATABASE IF EXISTS` first (do not copy `scripts/check_contribution_caps.sh:20`), and on exit drops only the database it created. It builds and exports `DATABASE_URL` and the psql target explicitly and never inherits them (`Makefile:13-16` exports `.env`; `alembic/env.py:20` loads `.env`); it unsets or rejects `PGSERVICE` and `PGHOSTADDR`; it refuses unless the effective host of both connections is `localhost`, `127.0.0.1` or `::1`; before the first destructive command it asserts server-side that `current_database()` equals the scratch name; it fails (never skips) when `psql`, `alembic` or the server is missing; it uses synthetic values only. The done-check is negative cases the tester runs: a non-loopback host refuses, and a pre-existing scratch name refuses. The new steps stay in the `check` job and never receive any `secrets.*` (`check` uses none; only `migrate` reads the migration secret).
   - Assertions: a refusal exits non-zero and the message names the revision and says "no rows were changed"; the revision, read through a fresh connection, is still `0030` after BOTH refusals (kept permanently: it catches a future `transaction_per_migration` or `autocommit_block`); digests before and after cover all 11 owned tables and the six `USR_*` tables with non-zero row counts before; invitation fixtures have no duplicates; the clean path reaches `0025` per `alembic current`, then `upgrade head` reaches `0030`.
   - Seed script: the second synthetic user owns a row matching the health-plan `DELETE` predicate and its own template with fields; non-zero owner row counts per owned table are asserted after the load; the seed runs under `psql --single-transaction` with every refusal before any write; a missing or unknown owner exits non-zero with the message (`psql` treats `:'var'` inside `DO $$...$$` as literal text and `\quit` exits 0, so the refusal is built to exit non-zero and the check asserts both exit code and message).
   - New Make targets `downgrade-check` and `seed-real-check` run as two steps in the existing `check` job (job name and branch protection unchanged).
3. **Owner-aware seed.** `04_seed_real.sql` takes the owner from the psql variable `seed_owner_uid` and resolves an EXISTING `USR_USER`; it never creates a user (closed registration). Every insert into an owned table writes `"USER_ID"`; joins, `ON CONFLICT DO UPDATE ... WHERE` (about `04_seed_real.sql:129`, `:223`), the `NOT EXISTS` predicates (about `:13-18`, `57-63`, `150-155`, `192-198`) and both `DELETE`s are scoped to that owner. The seed change is limited to owner scoping, `ON_ERROR_STOP` and atomicity; `VALUES` literals are unchanged (finance reviewer confirms) and any content change is an `IMP-032` item. It refuses explicitly when a seeded employer name or template id belongs to another user (those keys are globally unique, `01_schema.sql:333`). `make seed-real` adds `-v ON_ERROR_STOP=1`, runs against the local container only and inserts the synthetic local owner (the same row as `03_seed_test.sql:12-14`) before the seed. The production step `Seed real data (production)` (`deploy.yml:201-213`) is removed (owner decision).
4. **Docs.** `pf-db` `AGENTS.md`, `docs/ci.md`, `docs/migrations.md`, `docs/development.md`, `docs/getting-started.md` (if `local-up-real` changes), `docs/tables.md` (seed row) and the `Makefile:148` comment state the real path: the GitHub Actions `migrate` job applies `alembic upgrade head` to Neon on every non-docs merge to `main`, after `check`. The `pf-db-migrate` Cloud Run Job text is removed (one sentence in `docs/ci.md` says this repository's workflow does not use a Cloud Run Job for migrations; the live job's existence is unverified). Rollback text: fix forward, never `alembic downgrade` against production; downgrades are verified only on disposable databases. The destructive-downgrade policy is added to `docs/migrations.md`. `pf-svc-user` is added as consumer and `USR_*` as domain. The root `AGENTS.md` ownership row adds `pf-svc-user` (C5).

Rejected alternatives:

- Option 2: guards and docs only, with a one-time local demonstration. About half a day cheaper, but no regression protection and the seed stays unchecked. Rejected.
- A data-preserving downgrade (export, then restore): rejected by the owner on 2026-12-28; the downgrades refuse.
- A separate job or workflow, a pytest/testcontainers harness, or a manual-only demo: rejected under section 10.

## 2. Current-code evidence

All paths are in `modules/pf-db`, read on 2026-12-28.

- `0026` `downgrade()` runs `DROP TABLE IF EXISTS` over six `USR_*` tables with no guard (`alembic/versions/0026_user_identity_workspace_schema.py:207-210`).
- `0027` `downgrade()` drops the index, the foreign key and `"USER_ID"` on 11 tables with no guard (`0027_income_user_ownership_expand.py:58-68`).
- `0028` (`:61-66`) and `0029` (`:31-45`) downgrades destroy nothing. `0030` refuses with an explicit exception when duplicates exist (`0030_invitation_pending_uniqueness.py:42-67`), documented at `docs/migrations.md:167-174`.
- `alembic/env.py:73` opens one transaction per command (`context.begin_transaction()`), so a refusal at `0027` inside `alembic downgrade 0025` is inferred to roll back the `0030` to `0028` steps too (inferred, not run; the check asserts the revision is still `0030`).
- `db/04_seed_real.sql` exists and inserts without `"USER_ID"` (lines about 9, 43, 69, 142, 167, 212) although the column is NOT NULL since `0028`. It has two unscoped `DELETE`s (about `:37-38` and `:237-239`). `make seed-real` lacks `ON_ERROR_STOP` (`Makefile:183-186`).
- The `migrate` job (`.github/workflows/deploy.yml:111-213`) runs `alembic upgrade head` against Neon on push to `main` and `needs: check`. The dormant step `Seed real data (production)` (`:201-213`) runs only when the repository variable `PF_ENABLE_PRODUCTION_REAL_SEED` is `true`; its comment says it stays disabled until an owner-aware contract exists.
- Docs still describing a Cloud Run Job or "no automatic deployment": `AGENTS.md:44-48,56,69-70,217,225,234-236`, `docs/ci.md:12,95-149,283-342`, `docs/migrations.md:11,347-351,537-567`, `Makefile:148`. `pf-svc-user` is missing from `AGENTS.md:101-113` and from the root `AGENTS.md` ownership row.
- `pf-svc-user` `tests/conftest.py:27-62` imports `0026` and `0030` with a stub `alembic` exposing only `op.execute` and calls `upgrade()` only. So `0026` must keep its imports to `from alembic import op`, and `upgrade()` must not change.
- `modules/pf-db/tests/` does not exist yet.

## 3. Placement

- `pf-db`: two migration files (`downgrade()` only), `db/04_seed_real.sql`, `Makefile`, `.github/workflows/deploy.yml` (`check` job steps; production step removed), `tests/acceptance/` (new), the docs of section 1 item 4.
- `pf-base`: one row of the root `AGENTS.md` (C5). Verified 2026-12-28: the root `AGENTS.md` is not a guard path (by name: `HOOK_PATHS`, `hooks_problem`, `check_push`, `names_problem`; line numbers drift; formerly `.claude/hooks/hook_shell.py:34-38`, `git_guard.py:146`), so `pf-agt-coder` writes C5 and `pf-agt-git` can publish it.
- Architect: not needed (no new service, contract change or ownership move).
- `pf-improvements`: records and roadmap.
- No domain, application or interface code changes; no consumer code changes.

## 4. Contracts

- HTTP, OpenAPI, `docs/api.md`, Postman: none.
- Schema: none. `alembic upgrade head` on Neon is expected to stay a no-op at the assumed `0030`.
- Migration contract: everything outside the `downgrade()` body of `0026` to `0030` is AST-identical (comparison against `main`); only `downgrade()` of `0026` and `0027` changes. The message form: `Cannot downgrade <revision>: <n> row(s) ... (no rows were changed) ...`, no values, no identifiers.
- Seed data contract (changes; needs an owner; local only): input is the psql variable `seed_owner_uid` naming an existing user; output is rows owned by that user; refusal before any write when the variable is missing, names no user, or a seeded unique key belongs to another user.
- Make targets: `downgrade-check`, `seed-real-check`. Both run only in CI and for the owner; `pf-agt-coder` does not run them.

## 5. Transaction, idempotency, rollback and error matrix

| Case | Result |
| --- | --- |
| Downgrade below `0027`, any non-null `"USER_ID"` in the 11 tables | Abort naming `0027`; no row changed; revision unchanged (`0030`) |
| Downgrade below `0027`, only NULL `"USER_ID"` or no rows | Existing DDL runs |
| Downgrade below `0026`, any `USR_*` row | Abort naming `0026`; no row changed |
| No such data | Both reach `0025`; `upgrade head` succeeds again |
| Seed with an existing owner, first run | Loads; rows owned by that owner |
| Seed run again | Digest over business columns unchanged, excluding `created_at`, `updated_at` and the surrogate `id` of `INC_PAY_PDF_TEMPLATE_FIELD` (template fields keyed by `(template_id, pdf_label_pattern, concept_id, confidence)`); other users' rows byte-equal, ids included (Amendment 3) |
| Seed with the variable missing or naming no user | Explicit refusal before any write |
| Seeded unique key owned by another user | Explicit refusal (covered by review only) |
| `make seed-real` against a non-local host | Not supported: local container only |
| Production merge | `check` green, `migrate` no-op at the assumed `0030`; no seed step |

## 6. Sequencing and ownership

`pf-db` owns the migrations, the seed, the checks and the docs. Order (plan Order): R0 -> gates and owner approval -> O1 owner reads and O1b owner decision F2 -> T1 (tester writes the scripts) -> C1-C4 in one `pf-db` branch (optional fail-before: CI wiring and tests before the guards) -> V1 -> O3 (the owner publishes the whole `pf-db` PR) -> merge and watch the run by SHA -> V2 (post-merge `pf-svc-user` suite run against `pf-db` `main`, zero skipped, run by the owner) -> O2 (after-merge variable deletion) -> C5 (`pf-base` `AGENTS.md` PR) -> R1 (closure records). Lane: after `IMP-052` (released); `IMP-032` rewrites sections 4 and 7 of the seed right after and must keep the owner-aware pattern; `IMP-049` and `IMP-047` follow (their text is amended by this item).

## 7. Test strategy

- `downgrade_guards.sh` and `seed_real_owner.sh` as in section 1 item 2, run in the PR `check` job; they fail (never skip) when `psql` or a server is missing, so a green run proves they ran.
- Negative cases: refusal with data at `0027` and at `0026`; unknown owner; missing variable; non-loopback `PGHOST`.
- Proof requirements: row digests and the revision before and after each refusal; second-run business-column digest equality of the seed (excluding `created_at`, `updated_at` and the surrogate `id` of `INC_PAY_PDF_TEMPLATE_FIELD`); a second synthetic user's rows unchanged.
- Whole-module AST equality of 0026-0030 against `main` except the body of `downgrade()`: imports, `revision`/`down_revision`, `_TABLES`/`_OWNED_TABLES`, `upgrade()` and every helper (step C2, validation only; not a CI job; output recorded in the plan evidence).
- V1 records the passed count with zero skipped; any skip fails V1 (`pf-svc-user` `tests/conftest.py:89-91` swallows a schema-load failure). V1 and V2 run with `PF_SVC_USER_DATABASE_URL` unset and record the header "disposable PostgreSQL started for integration tests" (Amendment 3).
- Consumer: `PF_DB_PATH=<pf-db checkout> make -C modules/pf-svc-user test` against the branch (V1) and again against `pf-db` `main` after the merge (V2, owner-run, same zero-skip rule), because the `pf-svc-user` suite imports `0026` and `0030`.
- Optional fail-before: land the CI wiring and tests first and show them red against the unguarded downgrades.

## 8. Documentation synchronization

`pf-db`: `AGENTS.md` (CI quick reference, consumers, `tests/acceptance/`), `docs/ci.md`, `docs/migrations.md` (path, rollback, destructive-downgrade policy), `docs/development.md`, `docs/getting-started.md` (if `local-up-real` changes), `docs/tables.md` (seed row), `Makefile:148` (a `Makefile` edit: part of the owner-published set), `README.md:20-21`. Amendment 2 adds `docs/ci.md:14-93`, `:147`, `:209-254`; `docs/migrations.md:400,412` and `:560-578`; `AGENTS.md:216-217,225` and the "separate controlled operation" sentence in the Workflow section (as plan step C4). Root `AGENTS.md`: ownership row. OpenAPI, Postman and every `docs/api.md`: no change (no contract change).

## 9. Rollout, compatibility, observability and rollback

Rollout: records PR; product and technical gates; owner approval; owner reads (O1) and decision F2 (O1b); tester writes the scripts; coder steps on one `pf-db` branch; V1; the owner publishes the whole `pf-db` draft PR (plan step O3); reviews; owner merges; watch the run by SHA (`check` green, `migrate` green as a no-op at `0030`); V2 post-merge `pf-svc-user` suite against `pf-db` `main` (owner); O2 variable deletion; `pf-base` `AGENTS.md` PR published by `pf-agt-git` (C5); closure records. Publishing is one PR per repository on the owner's explicit command. The owner publishes the whole `pf-db` PR: the owner commits and pushes the branch with all `pf-db` files (`tests/acceptance/`, `alembic/versions/`, `db/04_seed_real.sql`, `docs/`, `AGENTS.md`, `README.md`, `Makefile`, `.github/workflows/deploy.yml`) and opens the draft PR; `pf-agt-git` does not touch `pf-db`, and any later review-fix push is also owner-made. Reason (read in code 2026-12-28; by name: `HOOK_PATHS`, `hooks_problem`, `check_push`, `names_problem`; the line numbers below drift and the names win, per Amendment 3): `.claude/hooks/git_guard.py:46` `HOOK_PATHS` includes `Makefile`; `hooks_problem` (`:167-176`, called at about `:246`, `:271`, `:303`) denies every `pf-agt-git` `switch`, `commit` and `push` while `git status --porcelain` shows a change under `.githooks`, `scripts/quality`, `Makefile` or `.pre-commit-config.yaml`; `check_push` (`:276-282`) runs `names_problem` over every path of every outgoing commit, so an owner commit containing `Makefile` or `.github/` makes a later `pf-agt-git` push of that branch fail; `:148` and `:150` block `.github` and `makefile` paths. A split publication cannot work in a reliable order, and the Makefile cleanliness rule applies to every repository whose `Makefile` is modified. `pf-agt-git` publishes the `pf-improvements` records PR and the `pf-base` `AGENTS.md` row (C5) on the owner's explicit command. `pf-agt-coder` may edit `deploy.yml` and `Makefile`: `.claude/hooks/coder_guard.py` has `PROTECTED = ()` (`:86`) and refuses writes only to its guard files and their folders (verified by reading the code, not by a live probe). The `Makefile:148` comment edit (C4) is part of the owner-published set. `docs/agents/hardening-status.md` (the `pf-agt-git` entry of IMP-054, slice 3a) describes the staged-set check but not this path list, so `git_guard.py` is the source.

Compatibility: no new revision; Neon is assumed to be at `0030` (unverified). The merge deploys (verification discipline item 8): the run re-runs a no-op upgrade and the idempotent base seed, and no production real seed.

Observability: the `check` job result; the `migrate` log.

Rollback: revert the `pf-db` PR. No production state to undo: downgrade code never runs in production and the production real-seed step was not enabled when last read (2026-12-13, IMP-052 recommendation :36); its current state is unverified. `pf-base` and `pf-improvements` PRs revert independently.

## 10. Cost

- Infrastructure: none. Tens of seconds added to an existing free GitHub-hosted job.
- API/provider usage: none. Data operations: none (scratch databases only). Engineering/operations: two scripts to maintain, and each seed rewrite (`IMP-032`) keeps the owner-aware form.
- Cheaper alternatives rejected: a separate job or workflow (new required check, same cost, more wiring); a pytest/testcontainers harness (`pf-db` has none); a manual-only demo (no regression protection).

## 11. Final decision, self-check and remaining approvals

Decision proposed: Option 1. Nothing in this section is an approval by itself: the Product-review and Tech-review lines are recorded as inputs (2026-12-28) and `Approved:` is recorded by the owner (2026-12-28, conversation).

### Owner decisions already recorded (2026-12-28)

`IMP-044` authorized at Project Queue rank 17 (owner-stated 2026-12-28, Project not read at that time; read 2026-12-29: rank 17, see the plan Evidence; `Approved:` recorded by the owner 2026-12-28); production path is the GitHub Actions `migrate` job to Neon; `0026` and `0027` refuse (no data-preserving path); the downgrade check and the `04_seed_real.sql` failure belong to `IMP-044`; the production real-seed step is removed; `pf-agt-coder` does not run `make downgrade-check` or `make seed-real-check`; C5 is part of this item.

### Self-check (not an approval)

- Product-owner criteria: value is a destructive rollback that can no longer silently delete users or income rows and a documented path that matches the real one; scope is bounded to `pf-db` plus one root row; no new product surface; cost zero; the acceptance criteria are checkable by command.
- Tech-lead criteria: upgrade path AST-identical outside `downgrade()` (AST check); one transaction rollback is inferred and asserted; a refusal changes no row; checks fail rather than skip; loopback-only; least privilege unchanged; the rollback is a revert.

Verification discipline mapping (`docs/agents/verification-discipline.md`):

| Item | How the plan closes it |
| --- | --- |
| 1 (a safeguard the code contradicts) | The guards and their checks run in CI; the docs are reconciled to the code with `rg` checks. |
| 3 (silent skips) | The scripts fail when `psql` or a server is missing; zero scripts run is `NOT RUN`, never `PASS`. |
| 4 (fail-open) | A missing or unknown owner variable refuses before any write; a non-loopback host refuses. |
| 7 (shared state leaking existence) | The seed refuses on a name or id owned by another user without echoing it beyond the key; globally unique keys are noted. Collision path covered by review only (privacy residual). |
| 8 (a merge that deploys) | The merge triggers a no-op `migrate`; the run is watched by SHA; no new revision. |
| 9 (checking the wrong thing) | The checks assert the revision and row digests, not only the exit code; AST comparison against `main`, not a text diff. |
| 11 (evidence leaks) | Synthetic values only; no connection strings, account identifiers or real employer names in scripts, docs or records. |
| 12 (rollback on paper) | The rollback is a revert; the downgrade path itself is exercised on a disposable database in every PR. |

### Risks

- Editing applied migrations: Alembic has no checksum; protection is AST-identity of `upgrade()` and the `pf-svc-user` import constraint.
- Single-transaction rollback is inferred (the check asserts it).
- The seed could write to another user's rows through globally unique names: owner scoping plus refusal; the collision path is covered by review only (privacy residual).
- `IMP-032` rewrites seed sections 4 and 7 right after and must keep the owner-aware pattern.
- The merge deploys; safe because no new revision.
- Agents do not run the checks: CI and the owner only.

### Unverified (kept explicit)

GitHub Issue 83 and its Project item (rank 17, owner-stated 2026-12-28, Project not read at that time; read 2026-12-29: rank 17, see the plan Evidence; Status); the live `pf-db-migrate` job; the variable `PF_ENABLE_PRODUCTION_REAL_SEED` (last read absent on 2026-12-13); the current Neon revision (assumed `0030`); whether `Database migration validation` is a required check. The owner reads these four before the merge (plan step O1) and records them in sanitized form.

### Gate conditions incorporated (Amendment 2, 2026-12-28)

Gate conditions applied (2026-12-28; the verdicts are recorded as inputs to the owner's approval); the blocking conditions are in sections 1, 3, 7 and here. Nothing below is an approval by itself.

- Stop rules: estimate 1.5-2.5 d (inferred); stop rule about 3 d; stop and report if the seed needs any change beyond owner scoping, `ON_ERROR_STOP` and atomicity (that work goes to `IMP-032`); if any difference appears outside the `downgrade()` body; if the revision is not unchanged after a refusal.
- Reviewers: every `pf-agt-sec-reviewer` run in this improvement uses `effort: high` (Level L); it reviews C1 (pipelines, `Makefile`) as well as T1, C2 and C3; the finance reviewer runs on C2 and C3.
- Owner decision (open; plan step O1b, before T1): either add `downgrade-check`, `seed-real-check` and `seed-real` to `MAKE_BLOCKED` in the coder guard (owner-applied; `.claude/hooks/coder_guard.py:107`, a guard file) or accept the text-only residual that `pf-agt-coder` does not run them (a program started by `make` is a documented gap).
- Residuals recorded at acceptance: the collision refusal is covered by review only (a test would put real employer names in an artifact) and `IMP-032` adds a collision test with synthetic names; the job names `Database migration validation` and `Apply migrations & seed database` and branch protection are unchanged; `IMP-047` accepts the `migrate needs: check` coupling until its rewiring.
- Owner step after merge: delete the repository variable `PF_ENABLE_PRODUCTION_REAL_SEED` if it exists, so reverting the PR cannot re-arm the old step.
- Brief criterion 10: `rg -n '04_seed_real|PF_ENABLE_PRODUCTION_REAL_SEED|Seed real data' .github` in `modules/pf-db` finds nothing.
- C4 scope grows as listed in brief Amendment 2, with a done-check that every `alembic downgrade` or `make rollback` mention in `AGENTS.md`, `README.md` and `docs` is reviewed by hand as local or disposable only, and the `pf-db` `AGENTS.md` consumer row takes the `pf-svc-user` database variable name from its source (`PF_SVC_USER_DATABASE_URL`, `modules/pf-svc-user/src/user_service/database.py:16`).

### Technical gate conditions incorporated (Amendment 3, 2026-12-28)

Conditions of the 2026-12-28 technical review; the Tech-review line records it as an input to the owner's approval (2026-12-28) and nothing below is an approval by itself. The same text is in brief Amendment 3 and the plan.

1. BLOCKING before T1 (matrix row "Seed run again", item 2 and plan T1): "digest equal" and "a re-run shall change no row" are false: `04_seed_real.sql:229` sets `updated_at = NOW()` and the template-field `DELETE` + `INSERT` (about `:237-247`) gives `INC_PAY_PDF_TEMPLATE_FIELD` new `BIGSERIAL` ids. A re-run leaves a digest over business columns unchanged, excluding `created_at`, `updated_at` and that surrogate `id`; template fields are keyed by `(template_id, pdf_label_pattern, concept_id, confidence)`; the second synthetic user's rows stay byte-equal, ids included.
2. BLOCKING V1 and V2: run with `PF_SVC_USER_DATABASE_URL` unset (`pf-svc-user` `tests/conftest.py:77-79` skips the migration replay when it is set); record the pytest header "disposable PostgreSQL started for integration tests" (`conftest.py:96`) with the passed count and zero skipped.
3. BLOCKING C3: the `USER_ID` done-check covers only the six owned-table inserts (about lines 9, 43, 69, 142, 167, 212); `INC_COMP_PROV` stays global; `INC_PAY_PDF_TEMPLATE_FIELD` has no `USER_ID` and its `DELETE` and `INSERT` are scoped through the owner's template.
4. Constraint wording: the upgrade path is AST-identical outside the `downgrade()` body, not byte-for-byte.
5. C4 adds `AGENTS.md:194` (`make rollback` to verify a downgrade) and `:224` (claims `alembic check` runs; CI runs `make migration-check`, `deploy.yml:92`), `docs/development.md:75,151`, `docs/migrations.md:199,432,533`.
6. Guard references in new text are by function name (`git_guard.py` `HOOK_PATHS`, `hooks_problem`, `check_push`, `names_problem`); the line numbers quoted in section 9 drift with uncommitted `pf-base` work and the names win. C5 is written on a branch cut from a clean `pf-base` `main`.
7. T1 negative cases: the owner is the default runner unless the `pf-agt-tester` guard is confirmed to allow `psql` and `alembic` against a local server (same pattern as V2).
8. The `0027` guard iterates `_OWNED_TABLES` instead of hard-coding the 11 names.
9. Non-blocking follow-up, out of scope: `make rollback` (`Makefile:154-156`) runs `alembic downgrade -1` against whatever `.env` provides, with no loopback guard; proposed to `IMP-049` (no `IMP-049` file edited here).

### Product gate conditions (2026-12-28)

Verdict of `pf-agt-product-owner`, 2026-12-28: APPROVED WITH CONDITIONS. It is an input to the owner's approval, not an approval; it is recorded in the Product-review line.

1. The owner closes the O1 reads before merge and records them sanitized: Neon revision is `0030`; `PF_ENABLE_PRODUCTION_REAL_SEED` is absent or false; Issue 83 is at Project rank 17; `Database migration validation` is a required check. If the revision is not `0030`, stop and re-gate.
2. The owner decides F2 (O1b) before T1 starts.
3. Stop rules hold: stop at about 3 d; stop if the seed needs anything beyond owner scoping, `ON_ERROR_STOP` and atomicity (it goes to IMP-032); stop on any difference outside the `downgrade()` body of `0026` to `0030`; stop if the revision is not unchanged after a refusal.
4. V1 and V2 report passed counts with zero skipped; any skip fails.
5. At acceptance record the post-merge migrate run (green, revision `0030`, by SHA), the O2 variable deletion, and the IMP-032 collision-test follow-up.
6. The `VALUES` literals stay unchanged; the finance reviewer confirms; no real values in tests or records.

Findings: O1 reads and F2 are unverified or open (Medium); the collision refusal is covered by review only (Low); the merge deploys, safe only if no new revision lands (Low).

### Remaining approvals

None open: the Product-review and Tech-review lines are recorded as inputs (APPROVED WITH CONDITIONS, 2026-12-28) and the owner recorded `Approved:` on 2026-12-28 (conversation).
