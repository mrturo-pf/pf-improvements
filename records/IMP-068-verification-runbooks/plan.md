# Plan: verification runbooks

Date: 2026-12-23

Status: draft 2026-12-23; both intake gates passed 2026-12-23; brief approved 2026-12-23; registered 2026-12-23, Issue #155; not started

Level: M

Scope: Ordered steps for `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 6).

## Dependencies

- Steps 1 and 2 touch no files and can run beside anything. Step 3 never runs in parallel with `IMP-066` if a role is edited.

## Steps

- [x] 0a. Product and technical gates run 2026-12-23, both approved with conditions, applied.
- [x] 0. Owner approval and registration, 2026-12-23; then the Issue, the manifest, the index and the roadmap entry follow `improvements/README.md` ("Registering a new improvement").
- [x] 1. Investigation (done 2026-12-24, see "Step 1 result") (read-only, `pf-agt-code-explorer`): list the required checks of each repository and, for each, whether it can skip silently, execute zero cases, or ignore a failed assertion. One line of evidence per check, no secrets.
- [x] 2. (done 2026-12-24) Choose one or two candidates with the owner; record why the others were left out.
- [x] 3. (done 2026-12-24) `pf-agt-coder` writes each runbook under `docs/agents/` in `pf-base` (five stages, at most 60 lines).
- [x] 4. (done 2026-12-24) Follow each runbook once on the exact tree: planted failing fixture fails, clean fixture passes; record counts here. Postman runbook and reference runbook both followed; counts in the change log (reference clean tree 303 passed, 0 skipped, 0 errors).
- [x] 5. (done 2026-12-24) Validate (criterion 6): `check_docs.py --strict` 0 findings; `pf-agt-diff-reviewer` READY on the runbooks, then a records review with one Medium wording fix, applied. Publication follows the owner's command (the runbooks are merged; the final records pull request is separate).
- [x] 6. (done 2026-12-24) Pilot note (criterion 5): would a skill have added anything? Record, then close or propose a new intake.

## Step 1 result (2026-12-24)

About 30 required checks reviewed (all repositories plus `postman/`; `gcp-scheduler-runner` excluded). Reviewed and sound: about 27. Checks that could pass without proving anything:

| # | Kind | Check | Evidence |
| --- | --- | --- | --- |
| 1 | silent skip | `pf-svc-reference` `make test` / `make check` run locally | `tests/conftest.py:94-100` skips every integration test when Docker is unavailable; `:108-115` skips when the pf-db SQL fixtures are missing; no `CI` guard (contrast: `pf-svc-income` `conftest.py:67-75` fails when `CI` is set). In CI the reusable workflow checks out pf-db into `_pf-db` and sets `PF_DB_PATH` (`pf-svc-common/.github/workflows/deploy-reusable.yml:275-309`), and `make test-cov` carries `--cov-fail-under=100` (`common.mk:156`), so the CI risk is reduced to "skip masked only if unit tests alone reach 100%"; the local green is the weak one. |
| 2 | zero executed | Postman smoke / payroll runs | Not real: `postman/scripts/run-postman-smoke.py:211-212` raises on `request_count == 0`; `run-postman-payroll-contracts.py:55-57` raises on a missing fixed request name. A runbook would only prove the guard works. |
| 3 | weak assertion | Postman collection | 59 of 69 requests have no own test script, but the collection-level `test` event asserts 2xx, response time and content type for all of them; status-only for those requests, a (c)-type residual, not a defect. |

Not reviewed: pf-db `identifier-check` and `agent-role-check`, the `dead-code`, `typecheck` and `dup-check` targets of reference and income, `check_docs.py` internals. Listed for the owner's completeness check (criterion 1).

Recommendation for step 2: candidate 1 (planted missing-Docker or missing-pf-db fixture that must fail the check run), optionally candidate 2 as a cheap second runbook. The item 9 default is not a live defect.

## Pilot note (criterion 5, 2026-12-24)

Would a skill form have added anything the Markdown runbook lacks?

- Discovery by the agent: marginal. The runbooks are followed by the owner or the main session on purpose; reviewers never run them, and `pf-agt-tester` may follow one only if the command fits its hook (brief, criterion 3). A skill would only help an agent that must find the runbook unprompted, and I know of no flow that asks for that today (judgement).
- Argument passing: none needed. The only variable is `PF_DB_PATH`, which the planted fixture sets inline; the Postman runbook takes a scratch path created in its own Launch stage.
- What the pilot did surface was not a packaging gap but a content gap: the first reference run errored on a cold container start and the original pass rule (skips only) would have missed it. Fixed in the runbook (zero skipped, zero errors; errors mean NOT VERIFIED).
- Conclusion: no evidence for a skill with two runbooks. Revisit only if runbooks multiply (about five, a judgement threshold, not a measured one) or an agent flow needs to run one unattended; that would be a new Level L intake, not part of this item.

## Change log

- 2026-12-23: drafted from the `Decepticon` review at the owner's order; not registered.
- 2026-12-23: registered (Issue #155); brief approved by the owner; Project Queue rank 14 ordered by the owner, set by the owner in the Project (the `pf-agt-git` form for it is the subject of `IMP-065`, not yet implemented).
- 2026-12-24: step 1 done (read-only investigation, CI workflow and Postman assertions read); list recorded above; waiting for the owner's choice in step 2.
- 2026-12-24: step 3 done: `docs/agents/verify-reference-silent-skip.md` (38 lines) and `docs/agents/verify-postman-zero-requests.md` (39 lines) written by `pf-agt-coder`; five stages each; `check_docs.py --strict` 0 findings.
- 2026-12-24: step 4, Postman runbook followed by the main session: planted empty collection, smoke exit 2, payroll exit 1; real collection smoke dry-run exit 0 with 24 requests selected; scratch removed, tree clean.
- 2026-12-24: step 4, reference runbook: planted fixture (`PF_DB_PATH` empty dir) 253 passed, 50 skipped (FAIL as intended); clean tree 253 passed, 50 errors (testcontainers images `ryuk` and `postgres:16-alpine` not local, pull blocked), so NOT VERIFIED. Runbook corrected: Doctor requires the images local; pass rule requires zero skipped and zero errors. Clean-tree run pending.
- 2026-12-24: step 2: the owner chose both candidates ("los dos"): the `pf-svc-reference` silent skip (the only real gap) and the Postman zero-request guard (not a live defect; the runbook proves the guard). Left out: the status-only assertion residual, since the collection-level test already asserts every response.
- 2026-12-24: step 5 review by `pf-agt-diff-reviewer`: READY, no High or Medium; three Low points (this record, a note that `__pycache__` and `.pytest_cache` may appear in the reference checkout, and that `| tail -3` hides the pytest exit code so the verdict rests on the counts) accepted without change except this entry.
- 2026-12-24: step 4 closed: with the images local (pulled on the VPN), the reference runbook clean tree gave 303 passed, 0 skipped, 0 errors (PASS) on the second run; the first run right after the pull gave 253 passed, 50 errors (testcontainers `TimeoutError` on the cold Postgres start), which the runbook rule correctly treated as NOT VERIFIED. Planted fixture earlier: 253 passed, 50 skipped (FAIL as intended). Note for the pilot: a cold first run can time out; a rerun counts only if it is fully clean (zero skipped, zero errors) and the first run's error is recorded, as here.
- 2026-12-24: steps 4, 5 and 6 done; pilot note recorded above (no skill recommended). Item ready to close once the owner sets the Project Status.
