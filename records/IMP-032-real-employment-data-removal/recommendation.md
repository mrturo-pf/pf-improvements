# Recommendation: real employment data removal

Date: 2026-12-10

Status: proposed; authorization pending

Level: L

Keep real employment data out of public repositories. Seed and test only synthetic
data, and load the real template into each environment through the existing template
API from a private, ignored source.

## Design

1. **Seed data (`pf-db`).** Remove section 7 (real template) and the real employers
   from `db/04_seed_real.sql`. Add a synthetic employer and template (for example
   `ACME-CHILE` and `acme-chile-v1`, pattern `(?i)acme`) to the test seed when local
   bootstrap needs one. Production rows stay: the seed's DELETEs are owner-scoped (`IMP-044`) and the production seed step is removed, so the seed never runs against production (corrected 2026-12-28; the earlier text said the seed never deletes, but two DELETEs exist).
2. **Tests (`pf-svc-income`).** Replace the fixture's template id, employer name, and
   match pattern with the synthetic values. Keep the 20 field patterns and all
   regression tests.
3. **Postman (`pf-postman`).** Set the collection variable `template_id` to an empty
   value with a description. Store the deployed value in a local, ignored Postman
   environment.
4. **Private template source.** Keep the real template JSON in an ignored local file
   (for example under the ecosystem root `secrets/`) and load it with
   `POST /payroll/templates` or `PUT /payroll/templates/{template_id}` through the
   gateway. Document the procedure without real values.
5. **Documentation.** Use generic wording in `pf-db/docs/tables.md`. Leave applied
   migration comments unchanged.

## Alternatives considered

- **Rename only the template id.** Rejected: the match pattern and employer rows
  still identify the employer.
- **Keep a private seed file applied by CI.** Rejected for now: adds secret
  management to the database pipeline; the template API already covers the need.
- **Rewrite git history.** Rejected: force-pushes across public repositories with
  forks and pull requests; current-state cleanup is proportionate.

## Rollout and rollback

Confirm the production template exists before merging the seed change. Deploy
`pf-db`, then verify the template with a read-only `GET /payroll/templates/{id}`. If
it is missing, reload it from the private source through the API. Each repository
change can be reverted independently.

## Cost and operational impact

No cloud cost. One manual, documented step when creating a new environment.

## Related improvements

- `IMP-030` AGENTS.md and README.md standard: discovered during phase 2.
- `HIST-019` PDF template management: introduced database-managed templates.
