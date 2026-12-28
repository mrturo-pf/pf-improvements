# Plan: real employment data removal

Date: 2026-12-10

Status: implementation pending; authorization required

Level: L

## Coordination gates

- [ ] Open the coordination Issue and add it to the `PF Ecosystem Improvements` Project.
- [ ] Decide where the private template definition is stored and who applies it.
- [ ] Decide whether historical records and migration comments keep the identifier.

## Preparation

- [ ] Read-only check: confirm the production template and its 20 fields exist
      (`GET /payroll/templates/{template_id}`); record only counts and status.
- [ ] Export the real template definition to the private, ignored location.

## Implementation

- [ ] `pf-db`: remove the real template and real employers from
      `db/04_seed_real.sql`, keeping the owner-aware pattern from `IMP-044`; add synthetic equivalents where local bootstrap needs
      them; update `docs/tables.md`.
- [ ] `pf-svc-income`: switch the unit-test fixture to the synthetic employer and
      template id; keep the field patterns and regression tests.
- [ ] `pf-postman`: empty the `template_id` collection variable and document the
      local environment value.
- [ ] Document the private load procedure (no real values) in `pf-svc-income`.

## Validation

- [ ] `pf-svc-income` unit tests pass.
- [ ] `pf-db` CI passes (`alembic upgrade head`, `alembic check`, seed application, `make seed-real-check`).
- [ ] After the `pf-db` deployment, a read-only check confirms the production
      template still exists.
- [ ] Repository-wide search finds no real employer identity outside approved
      historical exceptions.

## Rollback

Revert the repository changes independently. If the production template is missing,
reload it from the private source through the template API.
