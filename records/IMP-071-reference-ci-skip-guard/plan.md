# Plan: pf-svc-reference CI skip guard

Date: 2026-12-24

Status: draft 2026-12-24; both intake gates passed 2026-12-24; brief approved 2026-12-24; registered 2026-12-24, Issue #167; not started

Level: S

Scope: Ordered steps for `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 6).

## Dependencies

- Step 2 edits `modules/pf-svc-reference/tests/conftest.py`; no other open item may edit that file at the same time.
- Step 6 starts only after the pull request of step 5 is merged.

## Steps

- [x] 0a. Product and technical gates run 2026-12-24, both approved with conditions, applied.
- [x] 0. Owner approval and registration, 2026-12-24; the Issue, the manifest, the index and the roadmap entry follow `improvements/README.md` ("Registering a new improvement").
- [ ] 1. Evidence setup per the brief's test decision: `pf-agt-tester` or `pf-agt-coder` prepares the recorded commands of criteria 1 to 3 (evidence by recorded commands; no `tests/acceptance/` folder).
- [ ] 2. `pf-agt-coder` implements the `conftest.py` change in `modules/pf-svc-reference`: check pf-db before Docker, `if os.getenv("CI"): pytest.fail(msg)` else `pytest.skip(msg)`, same messages, both sites.
- [ ] 3. Run criteria 1 to 3 and record the counts here.
- [ ] 4. `make check` in `modules/pf-svc-reference` (criterion 4: 303 passed, 0 skipped, 0 errors) and `pf-agt-diff-reviewer` reviews the diff.
- [ ] 5. The owner publishes the pull request; the PR's CI log shows 303 passed and 0 skipped (criterion 5).
- [ ] 6. Follow-up docs-only runbook note in `pf-base` (`docs/agents/verify-reference-silent-skip.md`: any truthy `CI` makes a local run fail; the planted fixture now fails under `CI`).

## Change log

- 2026-12-24: drafted from the `IMP-068` investigation (step 1 result, item 1).
- 2026-12-24: product and technical intake gates passed with conditions, applied to the brief.
- 2026-12-24: brief approved by the owner ("Apruebo el brief y crea el Issue"); Project Queue rank 20 ordered by the owner, directly before `IMP-047`.
- 2026-12-24: Issue #167 created; registered (manifest, index, roadmap position `17a`).
