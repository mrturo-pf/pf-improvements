# Investigation: income per-user uniqueness

Date: 2026-12-11

Status: findings recorded; design pending

Level: L

## Trigger

Discovered while fixing user-scoped repositories in `pf-svc-income` (IMP-021,
`pf-svc-income` PR #65). Two natural-key constraints on user-owned income tables are
still global, so they ignore the ownership boundary that `USER_ID` introduced.

## Evidence

Verified in the `pf-db` schema reference (`db/01_schema.sql`, which mirrors Alembic
0026-0029) by listing every `UNIQUE` constraint on the ten user-owned income tables:

| Table | Constraint | Scope today | Natural owner scope |
| --- | --- | --- | --- |
| `INC_EMPLOYER` | `name VARCHAR(120) NOT NULL UNIQUE` | Global | `(USER_ID, name)` |
| `INC_PAY_PDF_TEMPLATE` | `template_id VARCHAR(80) NOT NULL UNIQUE` | Global | `(USER_ID, template_id)` |

No other owned table has a global natural-key `UNIQUE`. `INC_PAYROLL` is unique on
`(employer_id, accrual_year, accrual_month)`, which is already per-user because
employers are user-owned. `INC_PAY_PDF_TEMPLATE_FIELD` is owned through its parent
template.

`template_id` is the external, client-supplied identifier used in
`/payroll/templates/{template_id}`; the surrogate `id` is the foreign-key target for
template fields.

## Consequences

1. Two users cannot own an employer with the same name, or a template with the same
   external id. The second user's create fails even though the first user's row is
   invisible to them.
2. The failure discloses that the name or id exists in another account. For templates
   the conflict surfaces as a `400`, which is how a foreign existing id leaks.
3. Lookups by name during imports and by `template_id` are already scoped by user in the
   service after `pf-svc-income` PR #65, so relaxing the constraint does not by itself
   create ambiguous lookups, but it must be covered by tests.

## Impact assessment

Low today: the registration allowlist is limited, so few users can collide. It becomes a
functional and information-disclosure defect as soon as the allowlist grows, which is
the stated next phase of IMP-021.

## Ownership

- Schema (constraints, migration, schema reference): `pf-db`.
- Service behavior, error mapping, tests, and `docs/api.md`: `pf-svc-income`.
- Request catalog: `pf-postman` if a negative or duplicate case is documented there.

## Open questions

- Should the same-user duplicate keep its current status code, or move to a single stable
  `409` with a code that never differs between "yours" and "someone else's"?
- Is case-insensitive uniqueness of employer names wanted per user?
- Is any consumer relying on the global uniqueness (for example a lookup by name that
  assumes one row)?
