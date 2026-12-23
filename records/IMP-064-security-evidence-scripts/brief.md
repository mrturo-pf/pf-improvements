# Brief: deterministic security evidence scripts

Date: 2026-12-22

Status: approved 2026-12-23 by the owner (conversation), reserved decisions closed; registered 2026-12-22; owner approved the registration in the conversation; Issue [#151](https://github.com/mrturo-pf/pf-base/issues/151); brief approved 2026-12-22; implemented and merged 2026-12-23 (pf-base PRs 157 and 158); both acceptance gates ACCEPT WITH CONDITIONS 2026-12-23; released 2026-12-23: the owner checked the two flagged literals (synthetic)

Level: M (two new read-only scripts and tests in one repository; no contract, schema or deployment change)

Scope: Add two stdlib-only, PF-written scripts under `scripts/quality/` in `pf-base`: a secret detector with its own patterns that redacts values, and a lockfile and install-script checker for `pyproject.toml`, `package.json` and optional `requirements*`. Read-only, JSON output, tests, run by the owner or the main session. No required CI check and no product-facing CLI; running the new tests in the existing non-required `Hook tests` job is the only CI option, left to reserved decision 2.

Related artifacts: `scripts/quality/` in `pf-base`, `.agents/roles/pf-agt-sec-reviewer.md`, `records/IMP-063-security-audit-skill-adoption`.

Product-review: approved with conditions (pf-agt-product-owner, 2026-12-22; conditions applied below)

Tech-review: approved with conditions (pf-agt-tech-lead, 2026-12-22; conditions applied below)

Approved: 2026-12-22 by the owner (conversation): the brief as written, with its conditions. The two reserved owner decisions (criterion 4 one-off versus durable wiring; tests local-only versus the Hook tests job) stay open and are decided when the owner takes this task.

Superseded-by: none

Type: security

## Problem

`pf-agt-sec-reviewer` has no network access and no scanners, and the ecosystem has no deterministic evidence for secrets or for lockfiles and install scripts: `scripts/quality/` in `pf-base` holds only language and word-search checks. The role relies on scanner output that the brief provides, and nothing produces it.

## Objectives and acceptance criteria

1. Each script detects a planted fixture and never prints the secret value. The lockfile checker has no secret fixture: it has its own planted fixture (a manifest dependency missing from the lock, a lifecycle script).
2. Redaction: stdout, stderr, JSON, exception text and test assertion messages carry only `{path relative to root, line, rule id, "REDACTED"}`; no prefix, suffix, length or hash of a value. Error paths never include line content. Tests assert the planted value is absent from stdout and stderr on success and error paths.
3. Evidence, not proof of absence: the JSON carries a `limits` field (no git history, non-exhaustive patterns, "no findings" does not mean "no secrets"), and the sec-reviewer is told so.
4. Fixtures are obviously synthetic, built at test time from split fragments in a temp directory, never committed as literals, and must not trigger GitHub secret scanning or push protection.
5. Scan scope: git-tracked files only (`git ls-files` via an argv list) or an explicit path list whose paths must also be git-tracked (the script rejects ignored and untracked paths); never ignored or untracked files (modules have git-ignored `secrets/` folders); symlinks not followed; binary, oversized or unreadable files are reported, not silently skipped. Scripts only read the working tree; they never write or fetch.
6. Lockfile checker scope: `pyproject.toml` + `uv.lock` (manifest dependencies present in the lock; lock exists); `package.json` + `package-lock.json` (lock exists; `hasInstallScript` entries listed; root lifecycle scripts preinstall, install, postinstall and prepare listed); `requirements*` supported but optional. A `>=` or `^` range covered by a lock is not a finding. `tomllib` needs Python 3.11+.
7. Exit codes: 0 clean, 1 findings, 2 error. A documented run command and output shape in `scripts/quality/README.md`.
8. Tests live in `scripts/quality/tests/` and run with stdlib `unittest`; detector patterns must not match themselves, or are allowlisted by path plus rule (never a value).
9. Before merge, a run over every module checkout with the tracked-file scope; finding and false-positive counts (no values) go in the plan change log; high-false-positive rules are narrowed or dropped.
10. The `Documentation links` check and the repository validations pass.
11. Evidence handoff: the owner or the main session runs the scripts (the sec-reviewer is forbidden to run scanners: `.agents/roles/pf-agt-sec-reviewer.md:90`); the output goes to the sec-reviewer handoff, only counts go in the plan change log and never in this brief; a real hit goes to owner escalation and never to a public record.

## What IMP-063 slice 1 provides

IMP-064 depends on `IMP-063` slice 1 because that slice rewrites the sec-reviewer evidence-intake step and the supply-chain class of the checklist that this output feeds.

## Reserved owner decisions

1. Use: one-off for this change (role unchanged, stays Level M; recommended) versus durable role or orchestrator wiring (re-level to L; the owner commits `.agents/`).
2. Tests: run in the existing non-required `Hook tests` job (workflow change, triggers the sec-reviewer) or local only with the local run recorded as evidence (recommended: local only).

Amendment 1 (2026-12-23), which also records the owner's approval "IMP-064: Apruebo" (conversation, 2026-12-23) with both reserved decisions closed, supersedes the sentence of the `Approved:` line saying the two reserved decisions stay open. Owner decisions (conversation): (1) one-off use, the role unchanged, the item stays Level M; (2) tests local only, with the local run recorded as evidence, no workflow change. Both reserved decisions are closed.

## Non-objectives

- A required CI check (separate intake). Running the new tests in the existing non-required `Hook tests` job is the only CI option, left to reserved decision 2.
- A product-facing CLI.
- Installing `cyber-neo`, `gitleaks`, `semgrep` or `trivy`.
- Scanning git history.
- Dockerfile pip/uv install checks and GitHub Actions pin checks.

## Maintenance and follow-ups

Patterns and rules change only by normal pull request. History scanning, other ecosystems (Go, Docker) or auto-fix need a new intake. CI adoption would move or copy the scripts to `pf-svc-common` (owner of shared CI tooling) under a new intake.

## Affected repositories

`pf-base` (scripts and tests), `pf-improvements` (records).

## Dependencies and order

- Depends on `IMP-063` slice 1 merged.
- Never in parallel with `IMP-059`.
- Rollback: revert the pull request. No data, schema or contract changes.
- Cost: no cloud cost; about 2 h owner review.

## Queue

Position `3g4` in `portfolio-roadmap.md`, directly after `IMP-063` (`3g3`). The owner sets the Project `Queue rank`; the Project wins on a difference.
