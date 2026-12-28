# Brief: real employment data removal

Date: 2026-12-10

Status: proposed; authorization pending

Level: L

Type: privacy / data/schema

Scope: remove real employer identities and the real payslip template from tracked
files in public PF repositories while keeping production PDF import working.

## Objective

Public repositories contain only synthetic employers and templates. The real
template is loaded into each environment from a private source through the existing
template API.

## Non-objectives

- No deletion or modification of existing production rows.
- No change to the template API, schema, or matching logic.
- No git history rewrite.

## Affected repositories

`pf-db` (owner of seed data), `pf-svc-income`, `pf-postman`, and `pf-improvements`.

## Current behavior

See [`investigation.md`](investigation.md).

## Constraints

- Production must keep resolving the maintainer's real payslips after the change.
- Applied Alembic migrations are not edited.
- Schema and seed changes follow the `pf-db` workflow.
- No real employer names, payslips, salaries, or personal data in new artifacts.
- 2026-12-28: keep the owner-aware form of `db/04_seed_real.sql` from `IMP-044` and keep `make seed-real-check` green.

## Acceptance criteria

1. `pf-db` seed files contain no real employer names or real template; synthetic
   equivalents keep local bootstrap working.
2. `pf-svc-income` unit tests use a synthetic employer and template id while keeping
   the 20 generic field patterns and the existing regression coverage.
3. The Postman collection does not ship a real template id; deployed-environment
   values live in local, ignored Postman environments.
4. A documented private procedure loads the real template through
   `POST /payroll/templates`, and a production read confirms the template still
   exists after the seed change is deployed.
5. A repository-wide search finds no real employer identity in tracked files, except
   in historical records or migration comments explicitly approved to remain.

## Testing expectations

Existing template unit tests pass with the synthetic fixture. `pf-db` CI
(`alembic upgrade head`, the `IMP-044` downgrade and real-seed checks) passes. A read-only production check
confirms the template row is unaffected.

## Cost and operational questions

No cloud cost. Decide where the private template definition is stored.
