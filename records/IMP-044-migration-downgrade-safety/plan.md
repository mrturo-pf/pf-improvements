# Plan: migration downgrade safety

Date: 2026-12-12

Status: implemented and merged 2026-12-29 (R0 pf-improvements PR 253; pf-base PR 171, 172, 173; pf-db PR 61); NOT released: local evidence and the V2 consumer run recorded 2026-12-29, three owner items pending (see Evidence); earlier state: the recommendation of 2026-12-28 has the Product-review and Tech-review lines recorded as inputs (APPROVED WITH CONDITIONS, 2026-12-28) and `Approved:` recorded by the owner (2026-12-28, conversation) (rewritten 2026-12-28; publication model changed 2026-12-28)

Level: L

Related artifacts: [brief](brief.md), [recommendation](recommendation.md)

Paths below are in `modules/pf-db` unless stated. Publishing is one PR per repository on the owner's explicit command. For `pf-db` the owner publishes the whole PR (step O3): the owner commits and pushes the branch with all `pf-db` files and opens the draft PR; `pf-agt-git` does not touch `pf-db`, and any later review-fix push of `pf-db` is also owner-made. Reason (read in code 2026-12-28): `.claude/hooks/git_guard.py` `HOOK_PATHS` includes `Makefile` (guard references by name: `HOOK_PATHS`, `hooks_problem`, `check_push`, `names_problem`; the line numbers in this record drift and the names win, per Amendment 3); `hooks_problem` (`:167-176`) denies every `pf-agt-git` `switch`, `commit` and `push` (called at about `:246`, `:271`, `:303`) while `git status --porcelain` shows any change under `.githooks`, `scripts/quality`, `Makefile` or `.pre-commit-config.yaml` in that repository; `check_push` (`:276-282`) runs `names_problem` over every path of every outgoing commit, so an owner commit containing `Makefile` or `.github/` makes a later `pf-agt-git` push of that branch fail; `:148` and `:150` block `.github` and `makefile` paths. A split publication between the two actors therefore cannot work in a reliable order. The same Makefile cleanliness rule applies to every repository whose `Makefile` is modified. `pf-agt-git` publishes only the `pf-improvements` records PR and the `pf-base` root `AGENTS.md` row (C5), each on the owner's explicit command. Merging and the deploy watch are the owner's. `pf-agt-coder` never runs `make downgrade-check`, `make seed-real-check`, `psql` or `alembic upgrade|downgrade`: CI and the owner run them.

## Steps

### R0 records (`pf-improvements`)

- Allowed files: the records, roadmap and manifest edits of the 2026-12-28 intake (this record set, `IMP-049`, `IMP-047`, `IMP-032`, `IMP-052` plan notes, `portfolio-roadmap.md`, the `IMP-044` entry of `improvements.json`, generated files).
- Done: `python3 scripts/validate-improvements.py --write-generated` then `python3 scripts/validate-improvements.py` pass; no `Approved:` value written by an agent.
- Rollback: revert the records PR.

### T1 acceptance scripts (`pf-agt-tester`; security trigger: data access and outbound/host; `pf-agt-sec-reviewer`, `effort: high`)

- Allowed files: `tests/acceptance/downgrade_guards.sh`, `tests/acceptance/seed_real_owner.sh` (new folder).
- Done: both scripts follow recommendation section 1 item 2 and its Amendment 2 bullets: a uniquely named scratch DB made with `CREATE DATABASE` (never `DROP DATABASE IF EXISTS` first; do not copy `scripts/check_contribution_caps.sh:20`), drop only that database on exit, `DATABASE_URL` and the psql target built and exported explicitly (never inherited; `Makefile:13-16` exports `.env`, `alembic/env.py:20` loads `.env`), `PGSERVICE` and `PGHOSTADDR` unset or rejected, refusal unless the effective host of both connections is `localhost`, `127.0.0.1` or `::1`, a server-side assert that `current_database()` equals the scratch name before the first destructive command, failure (never skip) when `psql`, `alembic` or the server is missing, synthetic values only. Downgrade script assertions: non-zero exit plus a message naming the revision and "no rows were changed"; revision still 0030 read through a fresh connection after BOTH refusals (kept permanently: it catches a future `transaction_per_migration` or `autocommit_block`); before/after digests over all 11 owned tables and the six `USR_*` tables with non-zero row counts before; invitation fixtures without duplicates; clean path reaches 0025 per `alembic current`, then `upgrade head` reaches 0030. Seed script: second synthetic user owns a row matching the health-plan `DELETE` predicate and its own template with fields; non-zero owner row counts per owned table after the load; a missing or unknown owner exits non-zero with the message (exit code and message both asserted; `psql` treats `:'var'` inside `DO $$...$$` as literal text and `\quit` exits 0). `rg -in 'password=|postgres(ql)?://[^ ]*@' tests/acceptance` finds only the scratch loopback URL. The re-run digest assertion is the next bullet ("Seed re-run assertion").
- Seed re-run assertion (Amendment 3, BLOCKING before T1; replaces "a re-run changes no row" and "digest equal"): `04_seed_real.sql:229` sets `updated_at = NOW()` and the template-field `DELETE` + `INSERT` (about `:237-247`) gives `INC_PAY_PDF_TEMPLATE_FIELD` new `BIGSERIAL` ids. A re-run leaves a digest over business columns unchanged, excluding `created_at`, `updated_at` and that surrogate `id`; template fields are keyed by `(template_id, pdf_label_pattern, concept_id, confidence)`; the second synthetic user's rows stay byte-equal, ids included.
- Negative cases the tester runs (replace the `rg PGHOST` done-check): a non-loopback host refuses; a pre-existing scratch name refuses. Both run only against a local disposable server (loopback, a throwaway database), never a shared or remote one; the pre-existing name is created on that same local server for the case. The owner is the default runner unless the `pf-agt-tester` guard is confirmed to allow `psql` and `alembic` against a local server (same pattern as V2; Amendment 3). Record both outputs here as evidence.
- Validation: owner or CI run; before the guards the downgrade script is expected to fail (fail-before). The new `check` steps never receive any `secrets.*`.
- Rollback: delete the two files.

### C1 Makefile targets and CI wiring (`pf-db`; `pf-agt-sec-reviewer` for pipelines and `Makefile`, `effort: high`)

- Allowed files: `Makefile` (`downgrade-check`, `seed-real-check`), `.github/workflows/deploy.yml`. Publishing: both files belong to the owner-published `pf-db` PR (step O3; guard references in the header, by name: `HOOK_PATHS`, `names_problem`; line numbers drift). `pf-agt-coder` may write them (`coder_guard.py` has `PROTECTED = ()` at `:86` and path-protects only its guard files; verified by reading the code, not by a live probe); if a live write is refused, the owner applies the workflow and `Makefile` edits.
- Done: two steps in the `check` job after the caps step run the two targets, with no `secrets.*`; the `Seed real data (production)` step is deleted. `rg -n 'downgrade-check|seed-real-check' .github/workflows/deploy.yml Makefile` shows both; `rg -n '04_seed_real|PF_ENABLE_PRODUCTION_REAL_SEED|Seed real data' .github` finds nothing (brief criterion 10); job names `Database migration validation` and `Apply migrations & seed database` and branch protection unchanged (recorded at acceptance). `IMP-047` accepts the `migrate needs: check` coupling until its rewiring.
- Validation: the PR `check` run (CI).
- Rollback: revert the commit.

### C2 guards (`pf-db`; `pf-agt-sec-reviewer` and `pf-agt-finance-reviewer`)

- Allowed files: `alembic/versions/0026_user_identity_workspace_schema.py` and `alembic/versions/0027_income_user_ownership_expand.py`, `downgrade()` only.
- Done: a `DO $$ ... RAISE EXCEPTION $$` block before any DDL (0027 counts non-null `"USER_ID"` values over the 11 tables, iterating `_OWNED_TABLES` instead of hard-coding the names; 0026 counts rows over the `USR_*` tables); message names the revision and the count and says no rows were changed. Whole-module AST equality for 0026-0030 against `git -C modules/pf-db show origin/main:<file>`, comparing everything except the body of `downgrade()`: imports, `revision`/`down_revision`, `_TABLES`/`_OWNED_TABLES`, `upgrade()` and every helper; the output is recorded under Evidence below. Evidence step, run from the workspace root (read-only; every file must print `OK`):

  ```bash
  python3 -I - <<'PY'
  import ast, pathlib, subprocess
  V = pathlib.Path("modules/pf-db/alembic/versions")
  def norm(src):
      tree = ast.parse(src)
      for node in ast.walk(tree):
          if isinstance(node, ast.FunctionDef) and node.name == "downgrade":
              node.body = [ast.Pass()]
      return ast.dump(tree)
  for p in sorted(V.glob("002[6-9]_*.py")) + sorted(V.glob("0030_*.py")):
      old = subprocess.run(["git", "-C", "modules/pf-db", "show", f"origin/main:alembic/versions/{p.name}"],
                           capture_output=True, text=True, check=True).stdout
      print(p.name, "OK" if norm(p.read_text()) == norm(old) else "DIFF")
  PY
  ```

  Who runs it: the owner. `pf-agt-coder` cannot: `coder_guard.py` calls `split_segments` (line 311, drifts) and `hook_shell.py` (lines 109-110, drift) rejects multi-line commands ("multi-line commands are not allowed"), and the snippet is a multi-line heredoc; a single-line form is not possible either, because a multi-line `-c` string is also multi-line. `pf-agt-tester` may not (a tester run is not allowed to edit, and this is not a test file). The snippet only reads and prints; its logic is unchanged. The snippet reads `origin/main:` (the remote-tracking ref), which `git -C modules/pf-db fetch` updates; the owner runs that fetch first. A local `main` is not updated by a fetch, so the snippet does not read it. The fenced block is indented inside this list: copy it without the leading indentation, so the `PY` terminator starts at column 0. 0026 imports stay `from alembic import op`. Reviewed set 0026-0029 recorded (0028 and 0029 non-destructive). `pf-agt-sec-reviewer` runs with `effort: high`.
- Validation: AST comparison (the owner runs it, snippet above); `make downgrade-check` (CI/owner); `pf-svc-user` suite in V1 and again in V2 after the merge.
- Rollback: revert the commit.

### C3 owner-aware seed (`pf-db`; `pf-agt-sec-reviewer` and `pf-agt-finance-reviewer`)

- Allowed files: `db/04_seed_real.sql`, `Makefile` (`seed-real` recipe). Both files are published by the owner in step O3 (same coder-write status as C1: verified by reading, not by a live probe).
- Done: the owner comes from `seed_owner_uid` and must be an existing `USR_USER`; every insert into an owned table writes `"USER_ID"`; joins, `ON CONFLICT DO UPDATE ... WHERE` (about `04_seed_real.sql:129`, `:223`), the `NOT EXISTS` predicates (about `:13-18`, `57-63`, `150-155`, `192-198`) and both `DELETE`s are scoped to the owner; the seed runs under `psql --single-transaction` with every refusal before any write and exits non-zero on a missing or unknown owner; `VALUES` literals unchanged (finance reviewer confirms); `pf-agt-sec-reviewer` runs with `effort: high`; explicit refusal when a seeded employer name or template id belongs to another user; `make seed-real` has `-v ON_ERROR_STOP=1`, local container only, and inserts the synthetic local owner (same row as `db/03_seed_test.sql:12-14`) first. `rg -n 'seed_owner_uid' db/04_seed_real.sql Makefile` matches. `USER_ID` done-check (Amendment 3, BLOCKING): limited to the six owned-table inserts (`04_seed_real.sql` lines about 9, 43, 69, 142, 167, 212), each carrying `"USER_ID"`, reviewed by hand with `rg -n 'INSERT INTO' db/04_seed_real.sql` as the locator (no blanket `INC_|USR_` pattern). `INC_COMP_PROV` stays global; `INC_PAY_PDF_TEMPLATE_FIELD` has no `USER_ID`, and its `DELETE` and `INSERT` are scoped through the owner's template.
- Validation: `make seed-real-check` (CI/owner).
- Rollback: revert the commit.

### C4 `pf-db` docs

- Allowed files: `AGENTS.md` (also documents `tests/acceptance/` and lists `pf-svc-user`), `docs/ci.md`, `docs/migrations.md`, `docs/development.md`, `docs/getting-started.md` (if `local-up-real` changes), `docs/tables.md` (seed row), `Makefile:148` comment (a `Makefile` edit, so part of the owner-published set, step O3), `README.md`. Added by Amendment 2: `docs/ci.md:14-93` (old test job, Python 3.12, `alembic check`, `docker run`), `:147`, `:209-254` (`alembic downgrade -1` "connect directly", a `pf-db-rollback` job); `docs/migrations.md:400,412` ("every migration reversible", "critical for production safety") and `:560-578`; `README.md:20-21`; `AGENTS.md:216-217,225` and the "separate controlled operation" sentence in the Workflow section. Added by Amendment 3: `AGENTS.md:194` (`make rollback` to verify a downgrade) and `:224` (claims `alembic check` runs; CI runs `make migration-check`, `deploy.yml:92`), `docs/development.md:75,151`, `docs/migrations.md:199,432,533`.
- Consumer row: the `AGENTS.md` consumer row takes the `pf-svc-user` database variable name from its source (`PF_SVC_USER_DATABASE_URL`, read at `modules/pf-svc-user/src/user_service/database.py:16`, verified 2026-12-28; it was verified only as the test variable at `tests/conftest.py:26`).
- Done: every `alembic downgrade` or `make rollback` mention in `AGENTS.md`, `README.md` and `docs` is reviewed by hand as local or disposable only; `rg -n -i 'cloud run job|pf-db-migrate|no automatic deployment' AGENTS.md docs Makefile` finds only the one `docs/ci.md` sentence that says this repository's workflow does not use a Cloud Run Job for migrations; `rg -n 'pf-svc-user' AGENTS.md` matches the consumer and domain rows; `rg -n -i 'fix forward|downgrade' docs/migrations.md` shows the destructive-downgrade policy and the rollback text (never `alembic downgrade` against production).
- Validation: the repository docs check.
- Rollback: revert the commit.

### V1 consumer check

- Allowed files: none.
- Done: `PF_DB_PATH=<pf-db checkout on the branch> make -C modules/pf-svc-user test` passes with zero skipped tests; the passed count and the zero skipped are recorded here. Any skip fails V1 (`pf-svc-user` `tests/conftest.py:89-91` swallows a schema-load failure). Amendment 3 (BLOCKING): run with `PF_SVC_USER_DATABASE_URL` unset (`tests/conftest.py:77-79` skips the migration replay when it is set, so zero skipped would not detect it) and record the pytest header "disposable PostgreSQL started for integration tests" (`conftest.py:96`) with the passed count and zero skipped.
- Rollback: n/a.

### O1 owner pre-merge reads (before the merge)

- Allowed files: none (owner reads; the main session records sanitized results in this plan).
- Done: recorded in sanitized form, unverified until then: the Neon revision is 0030; `PF_ENABLE_PRODUCTION_REAL_SEED` is absent or false; Issue 83 is at Project rank 17 (owner-stated 2026-12-28, Project not read at that time; read 2026-12-29: rank 17, see Evidence); `Database migration validation` is a required check. Brief criterion 9 stays (post-merge `migrate` run succeeds with the revision still 0030).
- Rollback: n/a.

### O1b owner decision F2 (before T1)

- Allowed files: none (an owner decision; a guard edit, if chosen, is owner-applied).
- Open owner decision (F2): add `downgrade-check`, `seed-real-check` and `seed-real` to `MAKE_BLOCKED` in the coder guard (owner-applied; `.claude/hooks/coder_guard.py:107`, a guard file), or accept the text-only residual that `pf-agt-coder` does not run them (a program started by `make` is a documented gap). It is needed before implementation starts, so it sits with O1.
- Rollback: n/a.

### V2 post-merge consumer check

- Allowed files: none.
- Done: after the merge, `PF_DB_PATH=<pf-db checkout on main, after pulling the merge commit> make -C modules/pf-svc-user test` passes with zero skipped tests (same zero-skip rule as V1, with `PF_SVC_USER_DATABASE_URL` unset and the same pytest header recorded; Amendment 3); the passed count and the zero skipped are recorded here. The owner runs it (if the `pf-agt-tester` guard allows the command it may run it instead; not verified, so the owner is the default).
- Rollback: n/a.

### O2 after-merge step

- After the merge: the owner deletes the repository variable `PF_ENABLE_PRODUCTION_REAL_SEED` if it exists, so reverting the PR cannot re-arm the old step.
- Residuals recorded at acceptance: the collision refusal is covered by review only (a test would put real employer names in an artifact) and `IMP-032` adds a collision test with synthetic names.

### O3 owner publishes the whole `pf-db` PR

- Allowed files: every `pf-db` file of this item, committed by the owner: `tests/acceptance/`, `alembic/versions/`, `db/04_seed_real.sql`, `docs/`, `AGENTS.md`, `README.md`, `Makefile`, `.github/workflows/deploy.yml`. `pf-agt-git` does not touch `pf-db` (reason in the header, by name: `HOOK_PATHS`, `hooks_problem`, `check_push`, `names_problem`; line numbers drift).
- Done: the owner commits and pushes the `pf-db` branch and opens the draft PR on the owner's own command; `git -C modules/pf-db diff --stat main...<branch>` lists all files, including `Makefile` and `deploy.yml`. Every later review-fix push of the branch is also owner-made.
- Depends on: V1 passed and the owner's approval recorded.
- Rollback: revert the commit or the PR.

### C5 root `AGENTS.md` row (`pf-base`)

- Allowed files: `AGENTS.md` (ownership table, schema row).
- Done: `rg -n 'pf-svc-user' AGENTS.md` shows the schema row listing `pf-svc-user` among consumers. The root `AGENTS.md` is not a guard path (verified 2026-12-28; by name: `HOOK_PATHS`, `hooks_problem`, `check_push`, `names_problem`; line numbers drift; formerly `.claude/hooks/hook_shell.py:34-38`, `git_guard.py:146`), so `pf-agt-coder` writes this row and `pf-agt-git` publishes it on the owner's explicit command (the `pf-base` PR, after the `pf-db` merge).
- Amendment 3: write C5 on a branch cut from a clean `pf-base` `main` (the working tree carries uncommitted guard work, and `git_guard.py` `hooks_problem`, `check_push` and `names_problem` judge the staged set and the outgoing paths). Guard references in new text are by function name, not line number; the line numbers quoted elsewhere in these records drift and the names win.
- Rollback: revert the PR.

### Follow-up (non-blocking, out of scope; Amendment 3)

`make rollback` (`Makefile:154-156`) runs `alembic downgrade -1` against whatever `.env` provides, with no loopback guard. Proposed to `IMP-049`; no `IMP-049` file is edited by this item.

### R1 closure records (`pf-improvements`)

- Allowed files: this record set, the `IMP-021` closure note (added only at closure), `portfolio-roadmap.md`, `improvements.json`, regenerated files.
- Done: sanitized evidence of the watched merge run (`check` green, `migrate` green as a no-op at the assumed 0030, by SHA) and the Neon revision read by the owner; validation scripts pass.
- Rollback: revert the records PR.

## Order and dependencies

R0 -> gates and owner approval -> O1 owner reads and O1b owner decision F2 -> T1 -> C1-C4 on one `pf-db` branch (optional fail-before: C1 and T1 before C2 and C3) -> V1 -> O3 owner publishes the whole `pf-db` PR (needs V1 passed and the approval; `pf-agt-git` does not touch `pf-db`) -> owner merge and run watch by SHA -> V2 post-merge `pf-svc-user` run (owner) -> O2 after-merge step -> C5 (`pf-agt-git` publishes the `pf-base` row on the owner's command) -> R1. The records PR (R0, R1) is published by `pf-agt-git` on the owner's command. Rollback of O3 is a revert of the `pf-db` PR.

## Stop rules

Estimate 1.5-2.5 d (inferred); stop rule about 3 d. Stop and report if: the seed needs any change beyond owner scoping, `ON_ERROR_STOP` and atomicity (that work goes to `IMP-032`); any difference appears outside the `downgrade()` body of 0026-0030; the revision is not unchanged after a refusal.

## Evidence

Recorded 2026-12-29, sanitized. Entries marked `owner-reported` or `run id only, not tied to a SHA` are exactly that and are not verified by a read of the run.

Merged (2026-12-29):

- `pf-improvements` PR 253 (records, gates, approval, Amendment 3).
- `pf-base` PR 171 (`pf-agt-recorder` and guard-path publishing), PR 172 (coder guard blocks `seed-real`, `downgrade-check` and `seed-real-check`), PR 173 (C5: `pf-svc-user` listed as a consumer in the root `AGENTS.md` schema row).
- `pf-db` PR 61 (T1, C1, C2, C3, C4; branch `fix/imp-044-migration-downgrade-safety`, head commit `aee6b5b`).

Reviews:

- `pf-agt-sec-reviewer`: CLEAR on C1, C2 and C3; only Low findings on T1 (finding 2 fixed; findings 1 and 3 handled in C1 and the docs).
- `pf-agt-finance-reviewer`: NEEDS INFORMATION. The registry file `modules/pf-svc-income/docs/financial-rules.md` does not exist; the `VALUES` literals are byte-identical to `origin/main`.
- `pf-agt-diff-reviewer`: READY on the `pf-db` change.

O1 owner-side reads (via the `pf-agt-git` fixed read forms, 2026-12-29):

- Issue 83 is open at Project 1 rank 17 with Status Approved.
- `Database migration validation`, `Documentation language` and `docs-links / Documentation links` are the required checks of `pf-db` `main` (strict).

CI (fixed read form `gh run list`; fields `databaseId`, `status`, `conclusion`, `event`, `createdAt`, `updatedAt` only; no SHA, workflow name or jobs):

- PR branch runs 52442229739, 52442229198, 52442229301: `pull_request`, all completed/success, 2026-12-29 03:36 UTC. Run id only, not tied to a SHA.
- `main` push run 52442411365: completed/success, 2026-12-29 03:37:34 to 03:39:25 UTC. Run id only, not tied to a SHA.
- Production `migrate` run: completed successfully, `owner-reported` (not recorded by a read).

O1b owner decision F2: option A (owner, 2026-12-29), done in `pf-base` PR 172.

Follow-ups not done: `docs/connection-budget.md` still mentions a migration job and Cloud Run; `make rollback` has no loopback guard (proposed to `IMP-049`); `IMP-032` adds the collision test with synthetic names; hardening-status probe 17(a) not run; no `IMP` exists for `pf-agt-recorder`.

Local and consumer evidence (observed 2026-12-29 by the assistant in the owner's session, on a disposable local PostgreSQL 16 container on the loopback interface, removed afterwards, with the `pf-db` virtual environment; no host, port, password or connection string recorded):

- C2 whole-module AST comparison of `alembic/versions` 0026, 0027, 0028, 0029 and 0030 against `pf-db` commit `79eaa72` (`main` before the squash merge of PR 61), with the `downgrade()` bodies replaced by `ast.Pass`: `OK` for all five files. The diff of `alembic/versions` between `79eaa72` and `pf-db` `main` `a3ef75e` (after the merge) touches only 0026 (+24/-1) and 0027 (+25/-1).
- T1 negative cases, `tests/acceptance/downgrade_guards.sh` and `tests/acceptance/seed_real_owner.sh`, modes `negative-host` (refused, each exit 1: a non-routable test address, a reserved invalid name, `0.0.0.0`, `PGSERVICE`, `PGHOSTADDR`) and `negative-preexisting` (a pre-existing scratch name refused, exit 1, left untouched): all four PASS.
- Full runs: `downgrade_guards.sh` PASS (fixtures at 0030 with no duplicate invitations; the 0027 then 0026 downgrades refused with exit 1, business-column digests unchanged, revision still 0030 on a fresh connection; the clean path reached 0025 and `upgrade head` reached 0030). `seed_real_owner.sh` PASS (missing, empty and unknown owner refused with exit 3 and nothing written; the first load puts non-zero owner rows in every seeded table and leaves the second user's rows byte-equal; a re-run leaves the owner business digest unchanged). `make downgrade-check` and `make seed-real-check`: PASS both. No `pf_accept_*` database was left behind.
- V1 (on the branch) is superseded: the branch merged. V2 on `main` `a3ef75e`: `PF_DB_PATH=<pf-db checkout> make -C modules/pf-svc-user test` with `PF_SVC_USER_DATABASE_URL` unset: header line "pf-svc-user integration database: disposable PostgreSQL started for integration tests", 171 passed, 1 warning, zero skipped, exit 0.
- Neon revision: `pf-agt-cloud-auditor` read it through its fixed query `neon-migration-version` (wrapper `pf_cloud_read.py`): one row, version 0030, dated 2026-12-29 (time of day not captured). CAVEAT: the wrapper does not show which database it points at, so this read is not confirmed as the production database; the owner must confirm the route is production.

PENDING OWNER EVIDENCE (three items; nothing below is claimed; R1 closure, the `IMP-021` closure note and the released state wait for them):

- O2: the owner deletes the repository variable `PF_ENABLE_PRODUCTION_REAL_SEED` of `pf-db` if it exists (`gh variable list` first): PENDING.
- The `main` run tied to a SHA with the per-job conclusions of `check` and `migrate` (owner: `gh run view 52442411365 --repo mrturo-pf/pf-db --json headSha,conclusion,jobs`): PENDING.
- Owner confirmation that the Neon route used for the revision read is production: PENDING.

`IMP-032` rewrites the seed afterwards and keeps the owner-aware pattern; `IMP-049` and `IMP-047` amend their text to this item.

## Change log

- 2026-12-12: created as a four-line slice list.
- 2026-12-28: rewritten from the recommendation and brief Amendment 1 after the owner decisions of 2026-12-28 (rank 17, GitHub Actions to Neon path, refuse downgrades, check and seed failure in this item, production real-seed step removed, C5 included); no approval or review verdict recorded.
- 2026-12-28: amended for the blocking conditions of the product-owner and tech-lead recommendation gates (gate conditions applied; verdicts are inputs and the review fields stay pending until the owner records them): scratch-database safety, assertions, seed scoping and atomicity, whole-module AST check, wider C4 scope, owner steps O1 and O2, stop rules, reviewer effort, V1 zero-skip; no approval or review verdict recorded.
- 2026-12-28: wording and planning fixes from an independent review: `pf-agt-git` cannot stage `deploy.yml` or `Makefile` (owner step O3), the concrete AST snippet and its runner in C2, `effort: high` and local-only negative cases in T1, one wording for the rank 17 statement (owner-stated, Project not read), C4 ranges in the recommendation; no approval or review verdict recorded.
- 2026-12-28: owner decision Option A: the owner publishes the whole `pf-db` PR (O3), `pf-agt-git` publishes only the records PR and the `pf-base` row (C5); reason from `git_guard.py` (`HOOK_PATHS` with `Makefile`, `hooks_problem`, `check_push`); the C2 snippet is run by the owner (multi-line command rejected by `hook_shell.py:109-110`) with a fetch or `origin/main` note; order restated; no approval or review verdict recorded.
- 2026-12-28: third independent review, four Low fixes: the owner runs the C2 snippet (it now reads `origin/main:` after a fetch; copy it without the list indentation; brief criterion 4 aligned); effort wording "estimate 1.5-2.5 d (inferred); stop rule about 3 d" aligned across roadmap, plan and recommendation; new step V2 (post-merge `pf-svc-user` run, owner, zero skipped) and recommendation order matched to the plan; owner decision F2 split into step O1b before T1 (O2 keeps the after-merge items); "APPROVED WITH CONDITIONS" prose replaced by "gate conditions applied"; no approval or review verdict recorded.
- 2026-12-28: Amendment 3 (technical gate conditions): seed re-run digest over business columns (not "no row changes"), V1 and V2 with `PF_SVC_USER_DATABASE_URL` unset and the pytest header recorded, C3 `USER_ID` done-check limited to the six owned-table inserts, upgrade path "AST-identical outside `downgrade()`", wider C4 list, guard references by function name and C5 from a clean `main`, owner as default T1 negative-case runner, `_OWNED_TABLES` iteration, `make rollback` loopback follow-up proposed to `IMP-049`; no approval or review verdict recorded.
- 2026-12-28: product gate conditions (`pf-agt-product-owner`, APPROVED WITH CONDITIONS, an input) added to the recommendation: O1 reads before merge, F2 before T1, stop rules, V1/V2 zero skipped, acceptance records, unchanged `VALUES` literals; no approval or review verdict recorded.
- 2026-12-28: the Product-review and Tech-review verdicts (APPROVED WITH CONDITIONS, inputs to the owner's approval) and `Approved:` (by the owner, conversation) are now recorded; the earlier "no approval or review verdict recorded" and "pending" entries above are history.
- 2026-12-29: R1 draft (intermediate state): merged items and sanitized evidence recorded in Evidence (pf-improvements PR 253, pf-base PR 171, 172, 173, pf-db PR 61); status lines moved to implemented and merged, not released; owner evidence still pending (listed in Evidence); no closure, no `IMP-021` note, no approval or review line changed.
- 2026-12-29: evidence update (documentation only): C2 AST comparison, T1 negative and full runs, both make targets, V2 on `main` and the Neon revision read (with the production-route caveat) recorded in Evidence; PENDING list reduced to three owner items (O2 variable deletion, the `main` run tied to a SHA with per-job conclusions, Neon route confirmation); the "Project not read" wording of earlier entries is history, the Project was read 2026-12-29 (O1 reads in Evidence); status lines, manifest `next_action` and roadmap aligned; not released, no closure, no `IMP-021` note, no `Approved:`, `Product-review:`, `Tech-review:` or `Superseded-by:` line changed.
