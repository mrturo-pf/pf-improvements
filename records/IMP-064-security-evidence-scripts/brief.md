# Brief: deterministic security evidence scripts

Date: 2026-12-22

Status: registered 2026-12-22; owner approved the registration in the conversation; Issue [#151](https://github.com/mrturo-pf/pf-base/issues/151); not started

Level: M (two new read-only scripts and tests in one repository; no contract, schema or deployment change)

Scope: Add two stdlib-only, PF-written scripts under `scripts/quality/` in `pf-base`: a secret detector with its own patterns that redacts values, and a lockfile, pin and install-script checker for `requirements*`, `pyproject.toml` and `package.json`. Read-only, JSON output, tests, run by the owner or by CI.

Related artifacts: `scripts/quality/` in `pf-base`, `.agents/roles/pf-agt-sec-reviewer.md`, `records/IMP-063-security-audit-skill-adoption`.

Product-review: pending

Tech-review: pending

Approved: pending (the owner records it)

Superseded-by: none

Type: security

## Problem

`pf-agt-sec-reviewer` has no network access and no scanners, and the ecosystem has no deterministic evidence for secrets or for pins and lockfiles: `scripts/quality/` in `pf-base` holds only language and word-search checks. The role relies on scanner output that the brief provides, and nothing produces it.

## Objectives and acceptance criteria

1. Each script detects a planted fixture and never prints the secret value (the output carries file, line, rule and a redacted marker only).
2. One test per script.
3. The `Documentation links` check and the repository validations pass.
4. `pf-agt-sec-reviewer` receives the output as evidence in the brief.

## Non-objectives

- A required CI check (separate intake).
- Installing `cyber-neo`, `gitleaks`, `semgrep` or `trivy`.
- Scanning git history.

## Affected repositories

`pf-base` (scripts and tests), `pf-improvements` (records).

## Dependencies and order

- Depends on `IMP-063` slice 1 merged.
- Never in parallel with `IMP-059`.
- Rollback: revert the pull request. No data, schema or contract changes.
- Cost: no cloud cost; about 2 h owner review.

## Queue

Position `3g4` in `portfolio-roadmap.md`, directly after `IMP-063` (`3g3`). The owner sets the Project `Queue rank`; the Project wins on a difference.
