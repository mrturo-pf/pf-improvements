# Plan: migration downgrade safety

Date: 2026-12-12

Status: accepted with conditions 2026-12-29 (technical and product acceptance gates); follow-up steps FU4 DONE 2026-12-29 and FU1 DONE 2026-12-30 (pf-db PR 62 merged); FU2, FU3 and FU5 (pf-svc-user engine and connection budget) open; FU5c MERGED AND DEPLOYED (revision seen Ready; traffic split not read) 2026-12-30 (pf-svc-user PR 42, before FU5a, FU5b and FU5d: owner decision, a deviation from the plan order); D2 applied 2026-12-30 (owner decision; `pf-svc-user` PR 43, concurrency 10; live value and behaviour under load not verified); FU5a, FU5b (budget figure and D1 open; D2 applied), FU5d and the release decision open (FU5b draft proposal recorded 2026-12-30, pending FU5a and owner decision); the post-deploy health check was read 2026-12-30: no 5xx or crash seen in a short, low-traffic window; the early merge leaves pf-svc-user at pool_size=5 and max_overflow=0 while the budget covers two services; authenticated call still to verify (an observation, not acceptance of FU5c); not released (pf-db PR 61, 62; pf-svc-user PR 42; pf-base PR 171, 172, 173; pf-improvements PR 253, 254, 255, 257, 258); the three owner items are resolved (see Evidence) and brief criteria 1 to 10 are evidenced; both acceptance verdicts are recorded in the change log; the owner's release decision and the Project Status Released are not recorded; earlier state: implemented and merged 2026-12-29, owner items pending; the recommendation of 2026-12-28 has the Product-review and Tech-review lines recorded as inputs (APPROVED WITH CONDITIONS, 2026-12-28) and `Approved:` recorded by the owner (2026-12-28, conversation) (rewritten 2026-12-28; publication model changed 2026-12-28)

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

## Follow-up steps (owner decision 2026-12-29: completed within IMP-044)

The owner decided on 2026-12-29 (conversation) that no new Issue or IMP is created: the follow-ups that had no owner are completed inside this item (Issue 83) by the steps below. No step invents a rule, a figure or an approval.

### FU1 `connection-budget.md` wording (`pf-db`)

- Owner role: `pf-agt-coder` writes it; the owner publishes the PR only if it touches guard paths (`docs/` does not; `pf-agt-git` is not used for `pf-db`, see the header, so the owner publishes the `pf-db` PR on an explicit command).
- Repository: `pf-db`.
- Allowed files: `docs/connection-budget.md` only (approximate, unverified line numbers about 11, 33 and 55 at `a3ef75e`; the line numbers drift and the wording wins).
- Done: the "migration job" wording is removed (migrations run in the CI `migrate` job, not in a Cloud Run Job) and `pf-svc-user` is added to the consumers row; `rg -n -i 'migration job|cloud run job' docs` in `modules/pf-db` finds no stale claim (the one `docs/ci.md` sentence saying this workflow uses no Cloud Run Job is the accepted exception); the `pf-db` docs check passes.
- Depends on: nothing.
- Status 2026-12-30: DONE (`pf-db` PR 62 merged, commit `abd0c63`; `pf-db` main run 52642254611 success). The "not yet covered" note FU1 placed stays until FU5d replaces it.

### FU2 financial rules registry (`pf-svc-income` / ecosystem)

- Owner role: the owner decides; owner decision needed: create the registry or defer.
- Repository: `pf-svc-income` (file `modules/pf-svc-income/docs/financial-rules.md`, referenced by `pf-agt-finance-reviewer`).
- Allowed files: that file only, and only with content the owner supplies or approves. No financial rule or figure is invented by an agent.
- Done: EITHER the file exists with owner-approved content (and is published through a `pf-svc-income` PR), OR this plan records that the owner defers it with a stated reason and a date. The step states which; until then it is open.
- Depends on: nothing.

### FU3 hardening probe 17(a) (`pf-base`)

- Owner role: the owner runs the probe, or records why it is deferred.
- Repository: `pf-base` (`docs/agents/hardening-status.md`, item 17(a); read-only for this step).
- Allowed files: none (the result goes to this plan's Evidence).
- Done: the probe result (sanitized) or the owner's deferral reason is recorded in the Evidence section.
- Depends on: nothing.

### FU4 `pf-agt-recorder` retroactive record (agents) - DONE 2026-12-29

- Owner role: `pf-agt-coder` or the main session records it in this plan; no owner edit is needed.
- Repository: `pf-improvements` (this plan only).
- Allowed files: this `plan.md`.
- Done: the plan names the artifacts that define the role and states that no separate IMP is created, by owner decision of 2026-12-29. Recorded here as retroactive documentation of IMP-044's scope extension (the recorder and guard-path publishing were delivered with this item's `pf-base` work): the role file `.agents/roles/pf-agt-recorder.md`; the hook `.claude/hooks/recorder_guard.py` and its tests; `docs/agents/hardening-status.md` items 15 to 17; `pf-base` PR 171 (`pf-agt-recorder` and guard-path publishing). No separate IMP exists or will be created for it, by owner decision.
- Done check (observable): the plan lists these artifacts and each path exists in `pf-base` `main` (`ls .agents/roles/pf-agt-recorder.md .claude/hooks/recorder_guard.py` and `rg -n 'pf-agt-recorder' docs/agents/hardening-status.md` in `pf-base`, run by the owner or the main session).
- Depends on: nothing.

### FU5 `pf-svc-user` database engine and the connection budget (`pf-svc-user`, `pf-db`)

Owner decision 2026-12-29 (conversation): the owner answered "Si" to a question offering FU5 inside IMP-044 or a separate item (applying the FU1 honest note, the "not yet covered" note in `connection-budget.md`, and carrying the `pf-svc-user` code fix as a step of this plan); no new Issue or IMP. The owner may still choose a separate item; FU5 then moves. This step changes service behavior in `pf-svc-user`, so it needs the owner's approval, its own reviewers and the rollout order below.

- Owner role: owner approval required; implementer `pf-agt-coder` after `pf-agt-tester` writes the test first; the budget figure is the owner's decision with `pf-agt-tech-lead`.
- Repositories: `pf-svc-user` (FU5c) and `pf-db` (FU5a, FU5b, FU5d).
- Facts (read 2026-12-29 from the `pf-agt-tech-lead` capacity review and the assistant's reads; not all verified live):
  - (State before the 2026-12-30 deploy of pf-svc-user PR 42; since then the engine is shared per URL with pool_size=5, max_overflow=0.) `modules/pf-svc-user/src/user_service/database.py`: `create_database_engine` passes only `connect_args` and `pool_pre_ping=True`; `session_factory()` builds a new engine on every call (about line 38) and the request dependencies call it for each business route, so no pool limit ever applies and connections are bounded only by Cloud Run request concurrency. The `pf-svc-user` deploy workflow sets none, so the reusable-workflow default applies. Theoretical worst case stated by the tech lead: 2 revisions x 2 instances x 80 = 320, where 80 is the tech lead's assumed Cloud Run default concurrency (the reusable workflow default was not read by the reviewer); theoretical, not verified live.
  - The outbox job also creates an engine (one session per run, engine disposed in a finally block; `job.py` about lines 76 and 86).
  - `pf-svc-reference` and `pf-svc-income` create the engine once per process with explicit limits.
  - Cloud Run max instances read 2026-12-29: 2 for `pf-svc-user`, `pf-svc-reference` and `pf-svc-income` (minimum instances and concurrency were not exposed).
  - The approved budget (`modules/pf-db/docs/connection-budget.md`, 80) covers two services; three services at pool 5 total 90, above 80.
- Risk: (State before the 2026-12-30 deploy of pf-svc-user PR 42; since then the engine is shared per URL with pool_size=5, max_overflow=0.) the per-request engine is live in production today; traffic is low, so the visible cost is latency, not a verified incident.
- Steps, in order:
  - FU5a (owner reads and records, dated, in the `pf-db` doc "Provider evidence" section): `SHOW max_connections;`; the Neon compute size and autoscaling range; whether the service URLs use the Neon pooler (host only, never the secret); a per-role connection baseline (`SELECT usename, count(*) FROM pg_stat_activity GROUP BY 1;`); the Cloud Run concurrency and minimum instances of `pf-svc-user`.
    - Allowed files: `modules/pf-db/docs/connection-budget.md` (Provider evidence section) or the plan Evidence.
    - Done: dated entries exist for `max_connections`, compute size and autoscaling range, pooler yes/no (host only), per-role baseline, `pf-svc-user` concurrency and minimum instances.
  - FU5b (owner decision with `pf-agt-tech-lead`): the budget figure. Option 100: 3 services x 2 instances x 2 revisions x pool 5 = 60, plus 5 + 5 + 20 = 90 used, margin 10; valid only if the ceiling keeps 100 a small share (the tech lead suggests at most 25 percent, so `max_connections` >= 400; the threshold is the owner's). Option 80 with headroom 10 if the ceiling is low. Capping `pf-svc-user` at 1 instance and pool 3 were considered and rejected by the tech lead.
    - Allowed files: the plan Evidence and change log.
    - Owner decision D1 (open, PENDING): set an explicit `pool_timeout` for the `pf-svc-user` engine and map the pool timeout to HTTP 503. The SQLAlchemy default of 30 s (cited from memory by the reviewers, not read) makes a 6th concurrent request per instance wait up to 30 s and then surface as HTTP 500 on the proxy's critical path. The security reviewer suggested 5 to 10 s as a hardening note, not required by the budget document. It would need its own test first, the owner's approval and reviewers. If the owner defers it, record the reason. Needs from the owner: the proxy's request timeout.
    - Owner decision D2 (APPLIED 2026-12-30, owner decision; see "D2 applied" below; the wording that follows is the superseded "open, PENDING" text): whether to set Cloud Run concurrency for `pf-svc-user` explicitly. With `pool_size=5` and `max_overflow=0` per instance and the reusable deploy workflow default concurrency (the tech lead assumed 80; the reviewers did not read the reusable workflow default), requests above 5 in flight per instance queue on the pool. The Cloud Run wrapper did not expose concurrency or minimum instances (read 2026-12-29: max instances 2 only), so the owner reads them (FU5a) before deciding.
    - D2 applied 2026-12-30 (owner decision, after the draft below; the draft figure 100 and D1 remain open): `pf-svc-user` PR 43 added one input `concurrency: 10` in `.github/workflows/deploy.yml` (pinned reusable workflow `pf-svc-common@3272b32`; the default was 80); PR commit `612f5f4`, merge commit `88189b3`. Main run 52648162064 (push, head `88189b3`) completed success on 2026-12-30 (00:42:51Z to 00:47:39Z UTC): Detect release changes, Test & lint, Build & security scan, Deploy service to Cloud Run, Verify deployed service health and Notify deployment success success; Notify deployment failure skipped. Reviews before publication: `pf-agt-diff-reviewer` READY (one Low wording fixed) and `pf-agt-sec-reviewer` CLEAR (hardening notes: watch 429 and latency alerts for the first days; the introspection path is the delicate one, proxy timeout 30 s, no retry). Limits: the smoke check has an empty `smoke_url`, so "Verify deployed service health" proves only that the new revision started and answered its health route; the live concurrency value, the live max instances and any proxy or gateway quota were NOT read (the auditor wrapper does not expose them); the owner's authenticated call and a repeat log read after real traffic are open. D2 is therefore "applied, live value and behaviour under load not verified". Production state now: one shared engine per URL with `pool_size=5`, `max_overflow=0`, `pool_recycle=300`, pre-ping; concurrency 10 per instance and max instances 2 (default, not read live), a ceiling of 20 simultaneous requests; `pool_timeout` still the default 30 s and no 503 mapping (D1 OPEN); budget still 80 (figure OPEN; FU5a not done).
    - FU5b draft proposal (tech-lead, 2026-12-30; not approved; its D2 part is now applied, see above). Status: draft proposal recorded, owner decision pending (budget figure and D1). A read-only consultation the owner requested; a DRAFT, not a decision: the owner has NOT approved any figure, D1 or D2, and the FU5a readings are not available. D1 and D2 stay open. Verdict: APPROVED WITH CONDITIONS for budget 100, final only if FU5a shows `max_connections` >= 400 and no lower pooler-specific limit.
      - Facts checked in the deployed code (`pf-svc-user` main `b2b6715`): `database.py` sets `pool_size=5`, `max_overflow=0`, `pool_recycle=300`, `pool_pre_ping=True` and no `pool_timeout`; `QueuePool` default timeout 30 s in SQLAlchemy 2.0.x (checkout .venv has 2.0.58; the image version was not read; pyproject allows `>=2.0.36,<2.1`); `deploy.yml` passes neither concurrency nor max instances, and the pinned reusable workflow defaults them on every deploy to concurrency 80, max instances 2, min instances 0, request timeout 300 s (live values not read; they should match unless changed by hand); `/health` does not touch the database; one repository dependency per route, so one connection per request; nothing catches `sqlalchemy.exc.TimeoutError`, so pool exhaustion is an unhandled 500 (a 502 on the proxy introspection path, whose timeout is 30 s, no retry); the outbox job uses 1 connection per run and disposes its engine; the FU1 note in `connection-budget.md` ("engine per request") is now false and FU5d removes it.
      - Assumptions (not verified): 901 `max_connections` from 2026-10-13; pooler use unknown; outbox frequency and overlap unknown; Cloud Run scale-out target about 60 percent of concurrency.
      - Not read: live Neon and Cloud Run state, outbox frequency.
      - (1) Budget 100 with margin 10: applications 3 services x 2 revisions x 2 instances x 5 = 60, CI migrate 5, operators 5, headroom 20 (outbox at most 2 of it): 90 used of 100, margin 10. Not 80 with headroom 10 (margin 0); 1 instance or pool 3 rejected. What FU5a can change: `max_connections` < 400 breaks the owner's 25 percent threshold; 320 to 399 fits only 80 and pools must shrink; below about 280 even today's 70 breaks it (redesign: Neon pooler or pool 3); a pooler in use means comparing against the pooler limit; outbox overlap above twice raises its share.
      - (2) D1: `pool_timeout=5` (10 only if the Neon resume takes over 2 s) and map `sqlalchemy.exc.TimeoutError` only to 503 `{"detail":"DATABASE_BUSY"}` with `Retry-After: 2`, no request values echoed. A NEW test-first PR in `pf-svc-user`, not merged without the owner's order (a merge deploys): tests for `pool.timeout() == 5`, 503 on one business route and on the introspect route, other `SQLAlchemyError` still 500; `docs/api.md` documents the 503 and `pf-postman` is checked for an error-code catalog; reviewers: diff plus a light security review. Smaller option: only `pool_timeout=5` with one assertion, keeping the 500.
      - (3) D2: concurrency 10 in `modules/pf-svc-user/.github/workflows/deploy.yml` (optionally pin max instances 2); a guard path, so the owner publishes; a merge deploys; it does not need FU5a. Risk today is LOW with no immediate mitigation (one user, 60 s introspection cache, millisecond queries; strictly safer than before PR 42); exceeding 80 is an approval and documentation gap.
      - (4) FU5a minimum readings, in order: `SHOW max_connections` plus the Neon compute size and autoscaling maximum; whether each service URL uses the pooler (host only); `pg_stat_activity` count by user, including operator and agent roles; outbox tasks, parallelism and schedule; live Cloud Run concurrency and min instances.
      - (5) FU5d changes to `connection-budget.md`: status and date; delete the FU1 note; decision text 80 to 100 for three services plus migrate, operators, outbox and headroom; table row `pf-svc-user` | 2 | 5 | 10; rollout arithmetic 90/100, margin 10; runtime requirements (one shared engine per process, `pool_timeout=5` if D1 is approved, outbox rule); release gate `fleet_connections` <= 100 plus the 25 percent rule; provider evidence: a dated FU5a entry, the 2026-10-13 snapshot kept as history, and the 1.33 percent and "68 unused" sentences recomputed or marked historical; strict docs check.
      - Decisions reserved for the owner: the figure and the 25 percent threshold, D1 (full or smaller), D2 (decided and applied 2026-12-30), approval to open the D1 and D2 PRs, and the order to merge them.
    - Done: the owner's recorded budget figure, threshold, D1 and D2 decisions, with the `pf-agt-tech-lead` verdict.
  - FU5c (`pf-agt-tester` first, then `pf-agt-coder`, in `pf-svc-user`): one lazily created engine per database URL, shared process-wide (see the FU5c implementation status in Evidence: the plan's original wording was one process-wide engine; in production there is one URL, so one engine) so the missing-URL `RuntimeError` behavior holds; `pool_size=5`, `max_overflow=0`, `pool_recycle=300`, `pool_pre_ping=True` kept. First a failing unit test in `tests/test_infrastructure_unit.py` asserting that two `session_factory()` calls share the same engine and the pool settings. The Cloud Run concurrency decision is owner decision D2 under FU5b. Needs the owner's approval and its own reviewers (sec, diff).
    - Allowed files: `modules/pf-svc-user/src/user_service/database.py` and `modules/pf-svc-user/tests/test_infrastructure_unit.py` (test written first by `pf-agt-tester`).
    - Done: the new test fails before and passes after, the repository suite passes, explicit `pool_size=5`, `max_overflow=0`, `pool_recycle=300` and `pool_pre_ping=True`, one lazily created engine per database URL, shared process-wide (see the FU5c implementation status in Evidence: the plan's original wording was one process-wide engine; in production there is one URL, so one engine).
    - Status 2026-12-30: MERGED AND DEPLOYED (revision seen Ready; traffic split not read) (`pf-svc-user` PR 42, merge commit `b2b6715`, main run 52641525781 success). Merged before FU5a, FU5b and FU5d, contrary to the order stated in FU5 (owner decision; a deviation from the plan order, not an error). Production now runs `pf-svc-user` with `pool_size=5`, `max_overflow=0` and one engine per URL while the budget document still covers two services; D1 (`pool_timeout` default unchanged) and D2 (Cloud Run concurrency) stay open (superseded 2026-12-30: D2 is APPLIED, `pf-svc-user` PR 43; D1 stays open). See Evidence "FU1 and FU5c merge status".
  - FU5d (`pf-db`): update the budget figure and add the `pf-svc-user` row only after FU5a is recorded; the release evidence includes the calculation against the new budget; list the outbox job as counted inside the headroom.
    - Allowed files: `modules/pf-db/docs/connection-budget.md`.
    - Done: approved figure, `pf-svc-user` row in the table and the calculation, outbox job counted in headroom, the FU1 "not yet covered" note removed or replaced, strict docs check passes.
- Rollout order: `pf-db` documents the decision first, then the `pf-svc-user` merge (it deploys to production). Rollback is a revert. (Deviation 2026-12-30: the `pf-svc-user` merge happened first, by owner decision; see FU5c Status.)
- Done check (observable): the `pf-db` doc has the dated provider evidence, the approved figure and a `pf-svc-user` row; the `pf-svc-user` test passes in the repository suite; the "not yet covered" note placed by FU1 in `connection-budget.md` is removed or replaced by the approved row.
- Depends on: FU1 (the note FU5d replaces must be published first) and FU5a before FU5b and FU5d.

### Follow-ups that keep their homes (not part of this plan)

- `make rollback` has no loopback guard, and the optional `LOCK TABLE` before the guard counts: suggested home `IMP-049` (a suggested home, not yet agreed with that item's owner).
- The `IMP-032` collision test with synthetic names: stays in `IMP-032`.
- Python 3.14 (check) vs 3.12 (migrate): pre-existing; suggested home `IMP-047` (a suggested home, not yet agreed with that item's owner).

### Closure condition

`IMP-044` moves to released only when FU1 to FU5 are done or explicitly deferred by the owner in this plan, and the owner records the release decision (and sets the Project Status). Both acceptance entries of the change log stay as they are.

## Order and dependencies

FU1 to FU4 are independent of each other; FU5 follows FU1 (see FU5) (and its own FU5a to FU5d order); they run after the 2026-12-29 acceptance and before the release decision.

R0 -> gates and owner approval -> O1 owner reads and O1b owner decision F2 -> T1 -> C1-C4 on one `pf-db` branch (optional fail-before: C1 and T1 before C2 and C3) -> V1 -> O3 owner publishes the whole `pf-db` PR (needs V1 passed and the approval; `pf-agt-git` does not touch `pf-db`) -> owner merge and run watch by SHA -> V2 post-merge `pf-svc-user` run (owner) -> O2 after-merge step -> C5 (`pf-agt-git` publishes the `pf-base` row on the owner's command) -> R1. The records PR (R0, R1) is published by `pf-agt-git` on the owner's command. Rollback of O3 is a revert of the `pf-db` PR.

## Stop rules

Estimate 1.5-2.5 d (inferred); stop rule about 3 d. Stop and report if: the seed needs any change beyond owner scoping, `ON_ERROR_STOP` and atomicity (that work goes to `IMP-032`); any difference appears outside the `downgrade()` body of 0026-0030; the revision is not unchanged after a refusal.

## Evidence

Recorded 2026-12-29, sanitized. Entries marked `owner-reported` or `run id only, not tied to a SHA` are exactly that and are not verified by a read of the run.

Merged (2026-12-29):

- `pf-improvements` PR 253 (records, gates, approval, Amendment 3), PR 254 (records marking IMP-044 implemented, evidence pending), PR 255 (local and consumer evidence).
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
- `main` push run 52442411365: completed/success, 2026-12-29 03:37:34 to 03:39:25 UTC. Run id only, not tied to a SHA (tied to head SHA `a3ef75e` with per-job conclusions below).
- Production `migrate` run: completed successfully, `owner-reported` (superseded: job `Apply migrations & seed database` success, recorded below).

O1b owner decision F2: option A (owner, 2026-12-29), done in `pf-base` PR 172.

Follow-ups (owner decision 2026-12-29: no new Issue or IMP; FU1-FU4 are completed inside this plan, see "Follow-up steps"): the finance registry file `modules/pf-svc-income/docs/financial-rules.md` is absent (FU2); `docs/connection-budget.md` still mentions a migration job and Cloud Run (FU1); hardening-status probe 17(a) not run (FU3); no `IMP` exists for `pf-agt-recorder` (FU4). Follow-ups outside this plan: `make rollback` has no loopback guard; `IMP-032` adds the collision test with synthetic names; Python 3.14 vs 3.12 between check and migrate.

Deviations from the plan (recorded 2026-12-29, accepted with the conditions of the acceptance entries):

- V1 (pre-publish gate; step O3 says "Depends on: V1 passed") did NOT run before the `pf-db` PR was published. Consumer compatibility was proven after the merge by V2.
- No Neon read existed before the merge (O1 pre-merge read not done); the only Neon evidence is post-merge.
- The C2 AST comparison was run by the assistant against commit `79eaa72` (direct parent of `a3ef75e`), not by the owner against a fetched `origin/main`; per the `pf-agt-tech-lead` acceptance report (2026-12-29), the tech lead also read the diff itself and confirmed that only the `downgrade()` bodies of 0026 and 0027 changed.

Residual risks accepted (2026-12-29): finance reviewer NEEDS INFORMATION (registry file absent; no financial literal changed, `VALUES` byte-identical to `origin/main`); weak points of criteria 4 (AST reference and runner), 6 (per-job result of the PR runs not read), 7 (`fix forward|downgrade` check of C4 not re-run) and 9 (time of day of the Neon read missing; covered by the `migrate` job running `make migration-check` against Neon at head 0030 in run 52442411365).

Local and consumer evidence (observed 2026-12-29 by the assistant in the owner's session, on a disposable local PostgreSQL 16 container on the loopback interface, removed afterwards, with the `pf-db` virtual environment; no host, port, password or connection string recorded):

- C2 whole-module AST comparison of `alembic/versions` 0026, 0027, 0028, 0029 and 0030 against `pf-db` commit `79eaa72` (`main` before the squash merge of PR 61), with the `downgrade()` bodies replaced by `ast.Pass`: `OK` for all five files. The diff of `alembic/versions` between `79eaa72` and `pf-db` `main` `a3ef75e` (after the merge) touches only 0026 (+24/-1) and 0027 (+25/-1).
- T1 negative cases, `tests/acceptance/downgrade_guards.sh` and `tests/acceptance/seed_real_owner.sh`, modes `negative-host` (refused, each exit 1: a non-routable test address, a reserved invalid name, `0.0.0.0`, `PGSERVICE`, `PGHOSTADDR`) and `negative-preexisting` (a pre-existing scratch name refused, exit 1, left untouched): all four PASS.
- Full runs: `downgrade_guards.sh` PASS (fixtures at 0030 with no duplicate invitations; the 0027 then 0026 downgrades refused with exit 1, digests over whole rows of the 11 owned tables and the six `USR_*` tables unchanged, revision still 0030 on a fresh connection; the clean path reached 0025 and `upgrade head` reached 0030). `seed_real_owner.sh` PASS (missing, empty and unknown owner refused with exit 3 and nothing written; the first load puts non-zero owner rows in every seeded table and leaves the second user's rows byte-equal; a re-run leaves the owner business digest unchanged). `make downgrade-check` and `make seed-real-check`: PASS both. No `pf_accept_*` database was left behind.
- V1 not run; consumer compatibility proven post-merge by V2. V2 on `main` `a3ef75e`: `PF_DB_PATH=<pf-db checkout> make -C modules/pf-svc-user test` with `PF_SVC_USER_DATABASE_URL` unset: header line "pf-svc-user integration database: disposable PostgreSQL started for integration tests", 171 passed, 1 warning, zero skipped, exit 0.
- Neon revision: `pf-agt-cloud-auditor` read it through its fixed query `neon-migration-version` (wrapper `pf_cloud_read.py`): one row, version 0030, dated 2026-12-29 (time of day not captured). The wrapper does not show which database it points at; the owner confirmed the route is production (see "Owner evidence resolved" below).

Owner evidence resolved (2026-12-29, sanitized; owner statements marked as such):

- O2: the repository variable `PF_ENABLE_PRODUCTION_REAL_SEED` of `pf-db` does not exist: `gh variable list --repo mrturo-pf/pf-db --json name,updatedAt` returned `[]` and the Actions variables API `total_count` was 0. Nothing was deleted; O2 is satisfied.
- Main run tied to a SHA: run 52442411365 (event `push`, branch `main`), head SHA `a3ef75e5490fee475b814bf7f4ade2279906dacb`, conclusion success. Jobs: `Detect release changes` success; `Database migration validation` success; `Apply migrations & seed database` success (2026-12-29 03:38:40 to 03:39:08 UTC); `Notify - Success` success; `Notify - Failure` skipped. PR head `aee6b5b` runs: `CI / Documentation links`, `CI / Documentation language` and `CI / Deploy migrations to Neon`, all `pull_request`, success.
- Neon route: owner-confirmed (conversation, 2026-12-29, answer "Si" to the assistant's question) that the Neon route read by the `pf-agt-cloud-auditor` wrapper is the production database; the revision 0030 read above is therefore production evidence. The time of day of that read was not captured, so its order relative to the `migrate` run is not recorded; criterion 9 does not depend on it, because the `migrate` job also ran `make migration-check` against Neon at head 0030 in run 52442411365 (`deploy.yml` migrate job, `Makefile` `migration-check`).
- Read-only checks of the `pf-db` checkout at `a3ef75e` (clean), 2026-12-29: `rg -n '04_seed_real|PF_ENABLE_PRODUCTION_REAL_SEED|Seed real data' .github` finds nothing; `downgrade-check` and `seed-real-check` are steps of the `Database migration validation` job (`deploy.yml` lines 114 and 123, before the `migrate` job at line 131); `rg -n -i 'cloud run job|pf-db-migrate|no automatic deployment' AGENTS.md docs Makefile` finds only the `docs/ci.md` sentence; `pf-svc-user` appears in the `AGENTS.md` consumer and domain rows.

`IMP-032` rewrites the seed afterwards and keeps the owner-aware pattern; `IMP-049` and `IMP-047` amend their text to this item.

FU5c implementation status (recorded 2026-12-29 while uncommitted and unpublished; superseded by "FU1 and FU5c merge status" below, which states the current state):

- `src/user_service/database.py`: `create_database_engine` passes `pool_size=5`, `max_overflow=0`, `pool_recycle=300` and `pool_pre_ping=True`. `session_factory()` reads the env URL first (same `RuntimeError` when unset or empty) and reuses one engine per URL string kept in the module-level dict `_engines`, created lazily. Difference from the plan wording "one process-wide engine": the dict is keyed by URL, so a URL change at runtime gets its own bounded engine instead of being ignored; in production there is a single URL, hence one engine. Engines are never disposed (code comment `shortcut:`).
- Tests written first by `pf-agt-tester`: two failed before the change; one is a regression guard that passed before.
- Results reported by `pf-agt-coder`, not independently re-run by the reviewers: `make test` 174 passed, 0 skipped; `make lint`, typecheck and dead-code clean; `make test-cov` 100 percent.
- Reviews: `pf-agt-sec-reviewer` CLEAR (Low findings only); `pf-agt-diff-reviewer` READY (Low findings only); both could not run the gates.
- (2026-12-29 text, now false: "The `pf-svc-user` PR is NOT published; it must not be merged before FU5a, FU5b and FU5d land". The PR was merged 2026-12-30, see "FU1 and FU5c merge status".)
- Owner decisions pending (inside FU5b): D1 `pool_timeout` and HTTP 503 mapping, PENDING; D2 explicit Cloud Run concurrency, PENDING (details in FU5b) (superseded 2026-12-30: D2 is APPLIED, `pf-svc-user` PR 43; D1 stays pending).
- Follow-up note: the outbox job (`job.py`) takes up to one connection beyond the service pools; the budget document does not list it (FU5d lists it in headroom).

FU1 and FU5c merge status (observed 2026-12-29/30 UTC by the assistant with `gh` read commands; the owner stated in the conversation: "Ya mergee pf-db, pf-svc-user y pf-improvements"):

- FU1 DONE: `pf-db` PR 62 merged (commit `abd0c63` on `main`, "docs(db): describe the CI migrate job and flag pf-svc-user as outside the connection budget (IMP-044)"); `pf-db` main run 52642254611 (`push`) completed success (2026-12-30 00:03:47Z). The "not yet covered" note stays until FU5d replaces it.
- FU5c MERGED AND DEPLOYED (revision seen Ready; traffic split not read): `pf-svc-user` PR 42 merged (merge commit `b2b6715`, head `8bee756`); main run 52641525781 (`push`) completed success (created 2026-12-29T23:58:59Z, updated 2026-12-30T00:04:13Z).
- Deviation from the plan order (owner decision, not an error): FU5 stated that FU5c must not merge before FU5a, FU5b and FU5d; it merged first. Production effect: `pf-svc-user` now runs with `pool_size=5`, `max_overflow=0` and one engine per URL while `connection-budget.md` still covers two services; the `pool_timeout` default (D1) is unchanged and the Cloud Run concurrency (D2) is undecided (superseded 2026-12-30: D2 is APPLIED, `pf-svc-user` PR 43, see "D2 applied" under FU5).
- Post-deploy health read of `pf-svc-user` by `pf-agt-cloud-auditor` (2026-12-30, read-only wrapper, token minted by the owner; replaces "requested, result pending"). This is an OBSERVATION with the limits below, NOT acceptance of FU5c.
  - Revision: latest ready revision `pf-svc-user-00032-m8b`, Ready=True, max instances 2 (previous revision `00030-5h4`). The log timestamps show `00032-m8b` starting at about 2026-12-30T00:03:17Z, matching the deploy window (inferred: the describe verb returns no creation time and no traffic split, so "100 percent of traffic" is NOT verified).
  - Window since 2026-12-29T23:50Z up to the last entry at 2026-12-30T00:06:23Z: 0 HTTP 5xx responses, 0 container crashes, no timeout, pool, asyncpg or connection message visible; one request (GET health, 200 at about 00:03:52Z); 4 stderr lines at about 00:03:22Z at startup, followed by a healthy check 30 s later (the text is not returned by the verb, so those lines are not classified).
  - Limits: logs-read has no time-range option and returns no message text, with a 200-entry cap; the window is only about 3 minutes after the start and carries almost no traffic, so the shared engine, the pool of 5 and the queue were not exercised. This is NOT proof that the change works under load.
  - Next verification (owner): one authenticated call through the gateway to a route that reads the database (200 and normal latency), and a repeat of the log read after real traffic; Cloud Shell shows message text and the traffic split.
- `pf-improvements` PR 257 and PR 258 merged (258 records the FU5c status and the open D1 and D2 decisions).
- Open after this update: FU2 (owner decision: create or defer), FU3 (probe 17(a), owner), FU5a (owner reads), FU5b (budget figure, D1: owner with `pf-agt-tech-lead`; D2 no longer an open decision, applied 2026-12-30), FU5d (`pf-db` budget document, after FU5a and FU5b), verification of D2 (live concurrency and max instances, behaviour under load; open), the owner's authenticated call and a repeat log read after real traffic (the health read of 2026-12-30 saw no 5xx or crash in a short, low-traffic window), and the owner's release decision.

FU4: pf-agt-recorder retroactive record (2026-12-29): retroactive documentation of IMP-044's scope extension (the recorder and guard-path publishing were delivered with this item's `pf-base` work). Artifacts: the role file `.agents/roles/pf-agt-recorder.md`; the hook `.claude/hooks/recorder_guard.py` and its tests `.claude/hooks/tests/test_recorder_guard.py`; `docs/agents/hardening-status.md` items 15 to 17 (item 15 at line 160 holds the recorder description, item 16 is the `pf-agt-git` guard-path relaxation, item 17 the open gaps of items 15 and 16; numbers verified by reading the file); `pf-base` PR 171 (merged 2026-12-29). No separate IMP is created, by owner decision (2026-12-28 and 2026-12-29). Done check run from `pf-base`: `ls .agents/roles/pf-agt-recorder.md .claude/hooks/recorder_guard.py .claude/hooks/tests/test_recorder_guard.py` printed the three paths (all exist); `rg -n 'pf-agt-recorder' docs/agents/hardening-status.md` hit lines 160 (item 15) and 167 (a bullet after item 17); items: 15 at line 160, 16 at 161, 17 at 162 (17(a) at 163). FU4 is DONE; FU1 (in progress in `pf-db`), FU2 and FU3 remain open (2026-12-30: FU1 is DONE, see Evidence FU1 and FU5c merge status); IMP-044 is NOT released (accepted with conditions).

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
- 2026-12-29: IMP-044 product acceptance (pf-agt-product-owner): ACCEPTED WITH CONDITIONS; criteria 1-10 evidenced; conditions: record tech verdict, own open follow-ups, list residuals (criteria 4,6,7,9; finance registry file absent).
- 2026-12-29: Tech acceptance (pf-agt-tech-lead): ACCEPTED WITH CONDITIONS; criteria 1-10 met (pf-db a3ef75e, run 52442411365); record deviations (AST ref, V1 not run, no pre-merge Neon read), PRs 254-255, follow-up owners before Released. The owner's release decision is NOT yet recorded.
- 2026-12-29: owner decision (conversation): no new Issues or IMPs; the follow-ups without an owner are completed inside this item. Status reverted from released to accepted with conditions, not released; new section "Follow-up steps" (FU1-FU4, closure condition); the three owner items are resolved and recorded in Evidence (O2 variable absent, `main` run 52442411365 tied to head SHA `a3ef75e` with per-job conclusions, Neon route owner-confirmed as production); deviations and residual risks recorded in Evidence; Evidence wording corrected (V1 not run, whole-row digests, criterion 9 also proven by `make migration-check` against Neon); PRs 254 and 255 added to Merged; documentation only; no `Approved:`, `Product-review:`, `Tech-review:` or `Superseded-by:` line changed.
- 2026-12-29: FU4 done (retroactive `pf-agt-recorder` record in Evidence; no separate IMP, by owner decision); FU1 (in progress in `pf-db`), FU2 and FU3 open; IMP-044 stays accepted with conditions, not released; documentation only; no `Approved:`, `Product-review:`, `Tech-review:` or `Superseded-by:` line changed.
- 2026-12-29: FU5 added (owner decision, conversation: "Si" to applying the FU1 honest note and to carrying the `pf-svc-user` engine fix as a step of this plan; no new Issue or IMP): `pf-svc-user` database engine and the connection budget (FU5a to FU5d); needs owner approval and its own reviewers; the closure condition now reads FU1 to FU5; status: FU4 done, FU1 note pending publication, FU1-FU3 and FU5 open; IMP-044 stays accepted with conditions, not released; documentation only; no `Approved:`, `Product-review:`, `Tech-review:` or `Superseded-by:` line changed.
- 2026-12-29: FU5c implementation status and review outcome recorded (documentation only, nothing implemented here): uncommitted in `pf-svc-user`, sec CLEAR and diff READY with Lows only, engines kept per URL in `_engines`; two owner decisions added to FU5b and marked PENDING (D1 `pool_timeout` with HTTP 503 mapping; D2 explicit Cloud Run concurrency); outbox job connection noted as a follow-up for FU5d; IMP-044 stays accepted with conditions, not released; no `Approved:`, `Product-review:`, `Tech-review:` or `Superseded-by:` line changed.
- Correction 2026-12-29: the owner-decision entry above omitted that the same change (PR 256) also appended an accepted-with-conditions closure note to `records/IMP-021-multi-user-workspaces/plan.md`.
- 2026-12-30: FU1 DONE (`pf-db` PR 62, run 52642254611 success) and FU5c MERGED AND DEPLOYED (`pf-svc-user` PR 42, merge commit `b2b6715`, run 52641525781 success), the latter before FU5a, FU5b and FU5d by owner decision (recorded as a deviation from the plan order); `pf-improvements` PR 257 and 258 merged; post-deploy health check by `pf-agt-cloud-auditor` requested, result pending; statements now false (Status line, FU5c Status bullet, Evidence FU5c status, "unpublished, must not merge before" wording) corrected in place with the old text marked; FU2, FU3, FU5a, FU5b (D1, D2), FU5d, the health result and the release decision stay open; IMP-044 stays accepted with conditions, not released; documentation only; no `Approved:`, `Product-review:`, `Tech-review:` or `Superseded-by:` line changed.
- 2026-12-30 (later): post-deploy health read of `pf-svc-user` by `pf-agt-cloud-auditor` recorded in Evidence "FU1 and FU5c merge status" (replaces "requested, result pending"): revision `pf-svc-user-00032-m8b` Ready=True, 0 HTTP 5xx and 0 crashes in a window of about 3 minutes after the start, one health request; an OBSERVATION with limits (no traffic split or creation time, no message text, almost no traffic, so not proof under load), not acceptance of FU5c; next verification is the owner's: one authenticated gateway call to a database-reading route and a repeat log read after real traffic; documentation only; IMP-044 stays not released; no `Approved:`, `Product-review:`, `Tech-review:` or `Superseded-by:` line changed.
- 2026-12-30 (later, correction): review fixes, documentation only: the FU4 paragraph, the FU5c Risk bullet and the Facts bullet on the per-request engine are marked as the state before the 2026-12-30 deploy of `pf-svc-user` PR 42; references to the Evidence paragraph now use its heading "FU1 and FU5c merge status"; "no errors seen" is replaced by "no 5xx or crash seen in a short, low-traffic window" and the early merge (pool_size=5, max_overflow=0 while the budget covers two services) is stated; "MERGED AND DEPLOYED" now reads "(revision seen Ready; traffic split not read)"; open-items and PR lists aligned across files; no `Approved:`, `Product-review:`, `Tech-review:` or `Superseded-by:` line changed; IMP-044 stays not released.
- 2026-12-30 (later, FU5b draft): pf-agt-tech-lead DRAFT proposal for FU5b recorded under FU5 ("FU5b draft proposal (tech-lead, 2026-12-30; not approved)"; read-only consultation requested by the owner): APPROVED WITH CONDITIONS for budget 100, final only if FU5a shows `max_connections` >= 400 and no lower pooler-specific limit; D1 (`pool_timeout=5` and 503 `DATABASE_BUSY`) and D2 (concurrency 10) proposed; FU5a readings not available; the owner has approved no figure, D1 or D2, which stay open; FU5b status: draft proposal recorded, owner decision pending; documentation only; IMP-044 stays not released; no `Approved:`, `Product-review:`, `Tech-review:` or `Superseded-by:` line changed.
- 2026-12-30 (later, D2 applied): D2 recorded as APPLIED (owner decision after the tech-lead draft; the owner merged and wrote "Desplegado"): `pf-svc-user` PR 43 (`concurrency: 10` in `deploy.yml`, reusable workflow `pf-svc-common@3272b32`, default was 80; PR commit `612f5f4`, merge commit `88189b3`); main run 52648162064 success (00:42:51Z to 00:47:39Z UTC, all jobs success, failure notice skipped); diff reviewer READY, security reviewer CLEAR (watch 429 and latency first days; introspection path delicate: proxy timeout 30 s, no retry). Limits: the smoke URL is empty, so the health job proves only that the new revision started and answered its health route; live concurrency, live max instances and any proxy or gateway quota NOT read; authenticated call and a repeat log read after real traffic open. State: "applied, live value and behaviour under load not verified". Production: pool 5 per instance, concurrency 10, max instances 2 (default, not read live), ceiling 20 simultaneous requests; `pool_timeout` default 30 s, no 503 mapping (D1 OPEN); budget still 80 (figure OPEN; FU5a not done). The earlier "D2 open, PENDING" wording is marked superseded in place; documentation only; IMP-044 stays not released; no `Approved:`, `Product-review:`, `Tech-review:` or `Superseded-by:` line changed.
