# Plan: income per-user uniqueness

Date: 2026-12-11

Status: not started; the recommendation is pending, so these slices are provisional

Level: L

## 1. Decisions (before any change)

- [ ] Write `recommendation.md`: per-user constraints `(USER_ID, name)` and
      `(USER_ID, template_id)`, and the migration strategy for populated tables.
- [ ] Decide the same-user duplicate status code and error code, with no difference
      between "yours" and "someone else's" (no existence disclosure).
- [ ] Decide whether employer names are unique case-insensitively per user.
- [ ] Confirm no consumer relies on global uniqueness (name lookups, template lookups).

## 2. `pf-db` (schema owner)

- [ ] Alembic migration: add the per-user unique constraints, then drop the global ones,
      safe on populated data and with a documented rollback.
- [ ] Update `db/01_schema.sql`, `docs/tables.md`, and migration docs; respect the
      identifier-length policy.
- [ ] Apply and validate the migration before the dependent income release.

## 3. `pf-svc-income`

- [ ] Failing tests first: two users with the same employer name and template id; the
      same-user duplicate error; no cross-user existence disclosure (real PostgreSQL).
- [ ] Error mapping for the same-user duplicate; update `docs/api.md`.

## 4. `pf-postman`

- [ ] Add or adjust the duplicate and cross-user cases if the collection documents them.

## 5. Validation and release

- [ ] Run each repository's documented validation and the cross-repository integration
      check in dependency order (schema first).
- [ ] Publish sanitized evidence and update the coordination Issue.
