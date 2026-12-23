# Plan: deterministic security evidence scripts

Date: 2026-12-22

Status: registered 2026-12-22; not started

Level: M

Scope: Ordered steps for the two scripts of `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 11).

## Dependencies

- Blocked by: `IMP-063` slice 1 merged.
- Never in parallel with `IMP-059`.

## Steps

- [ ] Contract tests first (`pf-agt-tester`) in `scripts/quality/tests/`, run with stdlib `unittest`: a synthetic secret fixture for the secret detector and a planted missing-lock or lifecycle-script fixture for the lockfile checker, both built at test time from split fragments.
- [ ] Secret detector in `pf-base` `scripts/quality/`: own patterns, output only path, line, rule id and `REDACTED`, `limits` field, tracked-file scope, exit codes 0/1/2, stdlib only.
- [ ] Lockfile and install-script checker: `pyproject.toml` + `uv.lock`, `package.json` + `package-lock.json`, optional `requirements*`; JSON output, stdlib only (Python 3.11+).
- [ ] One test per script; `Documentation links` check and repository validations pass.
- [ ] `scripts/quality/README.md` documents the run command and output shape.
- [ ] Before merge, run both scripts over every module checkout (tracked-file scope); record finding and false-positive counts, no values, in the change log; narrow or drop noisy rules.
- [ ] `pf-agt-sec-reviewer` reviews the diff; the owner or main session runs the scripts and gives their output to it as evidence in the handoff (counts only in the change log).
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
