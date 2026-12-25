# Brief: pf-svc-reference integration tests fail in CI instead of skipping

Date: 2026-12-24

Status: registered 2026-12-24, Issue #167; brief approved by the owner 2026-12-24 (conversation: "Apruebo el brief y crea el Issue"); not started

Level: S (one test-support file in one repository, no contract, schema, endpoint or pipeline change). The runbook update is a separate docs-only change in `pf-base` after this one merges, so this item touches one repository (a second repository is a Level L trigger, `.agents/shared/change-levels.md:10`). Re-level if a workflow file or `pf-svc-common` must change.

Type: testing (test reliability)

Scope: `modules/pf-svc-reference/tests/conftest.py` skips every integration test when Docker is unavailable (`_ensure_docker`, about lines 94-100) and when the pf-db SQL fixtures are missing (`pg_url`, about lines 108-115), with no `CI` guard. `pf-svc-income` already fails in that case when `CI` is set (`tests/conftest.py`, `income_database_url`). Align `pf-svc-reference` with it: skip locally, `pytest.fail` when `CI` is set. Evidence from `IMP-068`: with `PF_DB_PATH` pointing at an empty directory, `pytest -q -rs` gives 253 passed, 50 skipped and a green exit; with the real tree and the images local it gives 303 passed, 0 skipped.

Why it matters: today CI is protected only indirectly (the reusable workflow checks out pf-db and `make test-cov` has `--cov-fail-under=100`), and a local `make test` can be green while skipping the 50 integration tests. The runbook `docs/agents/verify-reference-silent-skip.md` detects it by hand; the guard makes the check fail by itself where it matters.

Related artifacts: `records/IMP-068-verification-runbooks` (plan: "Step 1 result", change log), `docs/agents/verify-reference-silent-skip.md` and `docs/agents/verify-postman-zero-requests.md` in `pf-base`, `modules/pf-svc-income/tests/conftest.py` (reference pattern), `modules/pf-svc-reference/AGENTS.md`.

Owner decisions (conversation, 2026-12-24): fail only when `CI` is set, same as `pf-svc-income`, local behavior unchanged; a missing pf-db checkout also fails under `CI`; the runbook edit moves to a separate docs-only change; check pf-db before Docker, as `pf-svc-income` does (removes the one divergence and makes criterion 2 offline); evidence by recorded commands unless tests need no new `tests/acceptance/` folder.

Product-review: approved with conditions (pf-agt-product-owner, 2026-12-24; conditions applied)

Tech-review: approved with conditions (pf-agt-tech-lead, 2026-12-24; conditions applied)

Architect: not required

Approved: 2026-12-24 by the owner (conversation: "Apruebo el brief y crea el Issue"): the brief as written, with the conditions of both gates applied. Project Queue rank 20 ordered by the owner the same day

Superseded-by: none

Acceptance criteria (the dead Docker socket is `DOCKER_HOST=unix:///nonexistent.sock`; every command runs in `modules/pf-svc-reference` with `PATH=".venv/bin:$PATH"`, offline, and its counts go in the plan):

1. WHEN `CI` is set and the pf-db SQL fixtures are missing THE SYSTEM SHALL fail, not skip, with the existing pf-db message. verify: `CI=1 DOCKER_HOST=unix:///nonexistent.sock PF_DB_PATH=<empty scratch dir> pytest -q -rs` ends with 253 passed, 50 errors, 0 skipped, a non-zero exit, and the pf-db message in the error text. Offline, because the pf-db check runs before Docker.
2. WHEN `CI` is set, pf-db is present and Docker is unavailable THE SYSTEM SHALL fail with the existing Docker message. verify: the same command with the real `PF_DB_PATH` and the dead `DOCKER_HOST`: 253 passed, 50 errors, 0 skipped, a non-zero exit, the Docker message in the error text, and the run returns within 60 s (bounded, no hang).
3. WHEN `CI` is not set THE SYSTEM SHALL keep skipping with the same messages for both causes. verify: `env -u CI PF_DB_PATH=<empty scratch dir> pytest -q -rs` and `env -u CI DOCKER_HOST=unix:///nonexistent.sock pytest -q -rs` each end with 253 passed, 50 skipped, exit 0.
4. WHEN the dependencies are present THE SYSTEM SHALL run every integration test. verify: `make check` of `pf-svc-reference` passes with 303 passed, 0 skipped, 0 errors; `pf-agt-diff-reviewer` reviews the diff (a new branch, not trivial).
5. WHEN the pull request runs in CI THE SYSTEM SHALL show 303 passed and 0 skipped in the pytest summary of its own run log. verify: owner reads the job log; a green check alone is not enough.
6. The guard reuses the `pf-svc-income` pattern (`if os.getenv("CI"): pytest.fail(message)` else `pytest.skip(message)`) at both skip sites, with the same message text, and adds no env var, flag or helper.

Condition before merge: confirm from the reusable workflow (already read by the gate: pf-db checkout unconditional, `PF_DB_PATH` set, `ubuntu-latest`) or a real run that the first CI run after merge is green.

Non-objectives: no change to `pf-svc-income`, `pf-svc-common` or any workflow; no new required check; no coverage-gate change; no skip-count threshold; no `tests/acceptance/` folder created for this item; the runbook update (a note that any truthy `CI`, including `CI=false`, makes a local run fail, and that the planted fixture now fails under `CI`) is a follow-up docs-only change in `pf-base`.

Cut-line: if the change needs a workflow edit or a `pf-svc-common` change, stop and re-level.

Affected repositories: `pf-svc-reference` (the conftest change; `pf-agt-coder`) and `pf-improvements` (records). Follow-up, separate: `pf-base` runbook note.

Dependencies and order: none technical; `IMP-068` is released. Before the Queue rank is set, confirm no open item edits `modules/pf-svc-reference/tests/conftest.py` (the tech lead could not read the roadmap). Rollback: revert the pull request; merging deploys a new Cloud Run revision of `pf-svc-reference` with unchanged app code, low blast radius. Cost: none; effort about 0.25 d (inferred).

Queue: proposed just before `IMP-047` (roadmap order 18), behind the security and correctness block, or as an opportunistic quick win; the owner sets the Project `Queue rank`.
