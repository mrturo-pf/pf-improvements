# Plan: deterministic security evidence scripts

Date: 2026-12-22

Status: registered 2026-12-22; not started

Level: M

Scope: Ordered steps for the two scripts of `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 4).

## Dependencies

- Blocked by: `IMP-063` slice 1 merged.
- Never in parallel with `IMP-059`.

## Steps

- [ ] Contract tests first: a planted secret fixture and a planted unpinned-dependency fixture per script (`pf-agt-tester`).
- [ ] Secret detector in `pf-base` `scripts/quality/`: own patterns, redacted values, JSON output, stdlib only.
- [ ] Lockfile, pin and install-script checker: `requirements*`, `pyproject.toml`, `package.json`; JSON output, stdlib only.
- [ ] One test per script; `Documentation links` check and repository validations pass.
- [ ] `pf-agt-sec-reviewer` reviews the diff; the output of both scripts is given to it as evidence.
- [ ] [OP] The owner commits and publishes the pull request; merge.

## Rollback

Revert the pull request.

## Change log

- 2026-12-22: registered by the owner's approval in the conversation. No Issue exists yet; `issue_url` is null until the owner commands its creation.
