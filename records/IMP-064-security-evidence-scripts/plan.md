# Plan: deterministic security evidence scripts

Date: 2026-12-22

Status: implemented and merged 2026-12-23 (pf-base PR 157 `fc0fdd9`, PR 158 `816847b`; records PR 224); acceptance gates ACCEPT WITH CONDITIONS; released 2026-12-23 after the owner checked the two flagged literals (synthetic)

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
- [x] (2026-12-23) [OP] The owner published and merged the pull requests (`pf-base` 157 and 158; records 224); CI on `main` succeeded in both repositories.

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
- 2026-12-23: merged. `pf-base` PR 157 (`fc0fdd9`) and PR 158 (`816847b`), `pf-improvements` PR 224 (`ddaf7f1`); main CI succeeded in both repositories and the 47 tests pass locally (1 platform skip).
- 2026-12-23: technical acceptance gate (`pf-agt-tech-lead`): ACCEPT WITH CONDITIONS. Criteria 1 to 5 and 7 to 11 met; criterion 6 partial: `requirements*` files are not checked (declared in `limits`; no module uses them). Conditions: the owner checks the two flagged literals before release and records only "synthetic" or "escalated" (blocking); the owner's choice on `requirements*` (blocking); status lines (done here); follow-ups for the six git-ignored `uv.lock` files and the `pf-sheets` install-script.
- 2026-12-23: product acceptance gate (`pf-agt-product-owner`): ACCEPT WITH CONDITIONS, same conditions. The value is delivered (deterministic evidence at no cloud cost; the first run already found real items); `requirements*` is acceptable as a stated limit.
- 2026-12-23: owner decisions (conversation): the two literals are NOT yet checked, so the item stays unreleased; `requirements*`: the owner asked for a follow-up (not registered yet; no module uses `requirements*`, so it can be a small intake when needed); the git-ignored `uv.lock` files go to `IMP-050` as a precondition (Amendment 1 of its brief, draft), not to a new intake. The `pf-sheets` install-script finding is `fsevents`, an optional macOS-only dependency of the jest file watcher (checked in `package-lock.json`).
- Open for the owner: check the two literals (`modules/pf-ops-billing/tests/contract/billing_support.py`, lines 38 and 41; record only the outcome); freeze Amendment 1 of `IMP-050`; register the `requirements*` follow-up if still wanted; then release `IMP-064` (Project Status, Issue 151, roadmap, backlog).
- 2026-12-23: released by the owner's order. Condition 1 met: the owner checked the two flagged literals in the `pf-ops-billing` test support file: checked: synthetic (the outcome only; no value is recorded). Condition 2 (`requirements*`): the owner asked to register the follow-up now (see the new intake below once registered). The `uv.lock` follow-up went to `IMP-050` (Amendment 1, frozen the same day). Project Status set to Released and Issue 151 closed through `pf-agt-git`; the roadmap line and the backlog view updated in the same change.
