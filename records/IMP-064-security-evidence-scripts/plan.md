# Plan: deterministic security evidence scripts

Date: 2026-12-22

Status: implemented and reviewed 2026-12-23 in the `pf-base` working tree; awaiting the owner's commit and pull request (pf-base) and the owner's check of two flagged literals

Level: M

Scope: Ordered steps for the two scripts of `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 11).

## Dependencies

- Blocked by: `IMP-063` slice 1 merged.
- Never in parallel with `IMP-059`.

## Steps

- [x] (2026-12-23) Contract tests first (`pf-agt-tester`) in `scripts/quality/tests/`, run with stdlib `unittest`: a synthetic secret fixture for the secret detector and a planted missing-lock or lifecycle-script fixture for the lockfile checker, both built at test time from split fragments.
- [x] (2026-12-23) Secret detector in `pf-base` `scripts/quality/`: own patterns, output only path, line, rule id and `REDACTED`, `limits` field, tracked-file scope, exit codes 0/1/2, stdlib only.
- [x] (2026-12-23) Lockfile and install-script checker: `pyproject.toml` + `uv.lock`, `package.json` + `package-lock.json`, optional `requirements*`; JSON output, stdlib only (Python 3.11+).
- [x] (2026-12-23) One test per script; `Documentation links` check and repository validations pass.
- [x] (2026-12-23) `scripts/quality/README.md` documents the run command and output shape.
- [x] (2026-12-23) Before merge, run both scripts over every module checkout (tracked-file scope); record finding and false-positive counts, no values, in the change log; narrow or drop noisy rules.
- [x] (2026-12-23) `pf-agt-sec-reviewer` reviews the diff; the owner or main session runs the scripts and gives their output to it as evidence in the handoff (counts only in the change log).
- [ ] [OP] The owner commits and publishes the pull request; merge.

## Reserved owner decisions

- One-off use (role unchanged, Level M; recommended) versus durable role or orchestrator wiring (re-level to L; owner commits `.agents/`).
- New tests in the non-required `Hook tests` job (workflow change, triggers sec-reviewer) or local only with the local run recorded as evidence (recommended: local only).

## Rollback

Revert the pull request.

## Change log

- 2026-12-22: registered by the owner's approval in the conversation. Issue #151 holds the item.
- 2026-12-22: product and tech reviews approved with conditions; conditions applied to brief and plan.
- 2026-12-22: the owner approved the brief in the conversation; the two reserved decisions stay open until the owner takes this task.
- 2026-12-23: owner chose to widen the `pf-agt-tester` write guard to `scripts/quality/tests/` (its hook allowed only `modules/*/tests/` and `pf-svc-common/scripts/tests/`, so the tester was blocked on the first attempt). Prerequisite `pf-base` PR 157 (merged `fc0fdd9`): `tests_only.py` allows the directory for the tester; `coder_guard.py` blocks it for `pf-agt-coder` (sec-reviewer Medium: the coder could otherwise edit the tests to pass). Hook suite 1403 passed.
- 2026-12-23: implemented test-first. `pf-agt-tester` wrote 32 contract tests (they failed only because the scripts did not exist), `pf-agt-coder` wrote `scripts/quality/detect-secrets.py` and `check-lockfiles.py`. First security review: no Critical or High; Medium M1 (quadratic backtracking in the generic secret rule) and M2 (lockfile checker without symlink, size and shape guards), Lows (uncaught exceptions exited 1, TOCTOU and non-regular files). Fixed test-first (14 more tests, then the code); second security review CLEAR; third diff review READY after one more Low (path containment in the lockfile checker, test-first). Final: 47 tests, 1 skipped (a non-UTF-8 file name, refused by the macOS file system, so that case is not run here). `check_docs` strict 0 findings; language check passes.
- 2026-12-23: criterion 9, run over `pf-base` and the 8 module checkouts (tracked-file scope; counts only, no values). `detect-secrets`: the first pass of the generic rule gave 53 hits, nearly all false positives (variable and secret names, shell references, test headers, paths); the rule was narrowed (quoted literal of 12+ characters with a letter and a digit, no `$`, braces, parentheses or slashes) and gives 3 hits: 2 literals named PASSWORD and TOKEN in a `pf-ops-billing` test support file, not shown to be synthetic (owner to check; if real, escalate privately and never record the value) and 1 false positive in `pf-svc-common` tests. 0 files skipped, `incomplete` false everywhere. `check-lockfiles`: 6 `missing-lock` (`pf-db`, `pf-ops-billing`, `pf-svc-gateway-proxy`, `pf-svc-income`, `pf-svc-reference`, `pf-svc-user`) and 1 `install-script` (`pf-sheets`). The six `missing-lock` are real: each module has a `uv.lock` on disk but it is git-ignored, so the lock is not versioned. This is a supply-chain finding for the owner (version the locks, or record the ignore as intended; related to `IMP-025`), not fixed here.
- 2026-12-23: known limits (in each script's `limits` and the README): no git history, non-exhaustive patterns, unquoted, short or slash-containing secret values are not detected, `requirements*`, optional dependencies and `lockfileVersion` 1 are not checked, an incomplete scan still exits by findings (read `incomplete` and `skipped`). Handoff rule for the sec-reviewer: pass the JSON output, tell it to read `limits`, `skipped` and `incomplete`.
- Open for the owner: commit and publish the `pf-base` pull request for the scripts (they sit under `scripts/quality/`, which `pf-agt-git` cannot stage); check the two flagged literals; decide on the git-ignored `uv.lock` files and on the `pf-sheets` install-script.
