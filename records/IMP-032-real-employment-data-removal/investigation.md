# Investigation: real employment data removal

Date: 2026-12-10

Status: findings recorded; design pending

Level: L

Type: privacy / data/schema

## Scope

Tracked files in `pf-db`, `pf-svc-income`, `pf-postman`, and `pf-improvements` that
contain real employer identities or a real payslip template. Discovered during
`IMP-030` phase 2 (environment-coupling cleanup). Employer names are intentionally
not repeated in this record.

## Trigger

All PF repositories are public. A repository-wide search for maintainer-specific
references found a real payslip template identifier, a regular expression matching a
real employer's name, and a list of real employers in versioned seed data. Together
with the payroll domain, they disclose the maintainer's current and previous
employers.

## Findings

### Facts

1. The former git-tracked template file
   (`pf-svc-income/src/payroll/infrastructure/pdf_import/templates/<employer>/v1.json`)
   no longer exists. It was deleted in `pf-svc-income` commit `c26b056` when templates
   moved to `pf-db` tables (`HIST-019` PDF template management).
2. `pf-db/db/04_seed_real.sql` section 7 upserts the real template (template id,
   employer match pattern, and 20 field mappings) into `INC_PAY_PDF_TEMPLATE` and
   `INC_PAY_PDF_TEMPLATE_FIELD`.
3. `pf-db/.github/workflows/deploy.yml:202` applies `db/04_seed_real.sql` to
   production on deployment. The seed upserts and never deletes, so removing a
   section does not remove existing production rows.
   Correction 2026-12-28: that step was gated by a repository variable absent on 2026-12-13, and `IMP-044` removes it; the seed also has two `DELETE`s, which `IMP-044` scopes to the owner.
4. The same seed and `pf-db/docs/tables.md` list three real employers (current and
   previous) as seed rows of `INC_EMPLOYER`.
5. `pf-svc-income/tests/unit/infrastructure/pdf_import/test_templates.py` mirrors the
   real template as a hard-coded unit-test fixture, including the employer match
   pattern.
6. `pf-postman/pf-ecosystem.postman_collection.json` defines the collection variable
   `template_id` with the real template identifier for requests against deployed
   environments. The integration runner (`scripts/run-postman-integration.py`) already
   creates a synthetic `pflocal-<token>` template.
7. `pf-db/alembic/versions/0010_pdf_template_denormalization_fix.py` mentions the
   template id in a comment. Applied migrations are immutable.
8. Several historical records in `pf-improvements` (`HIST-010`, `HIST-018`, `HIST-019`,
   `IMP-011`) mention the template id as evidence.
9. The 20 field label patterns (for example `(?i)^SUELDO$`) are standard Chilean
   payslip terms and are not employer-specific.

### Inferences

- The template is still required in production: the match pattern lets the PDF
  import resolve the maintainer's real payslips. It can move out of the public
  repository but not be dropped.
- `POST /payroll/templates` already supports loading a template at runtime, so the
  real template does not need to be seeded from a public file.
- Previous git history keeps the current content; this improvement only cleans the
  current state.

### Unknowns requiring a decision

- Whether historical records and the migration comment are rewritten with a neutral
  placeholder or left as historical evidence.
- Where the private template definition is kept (local ignored file, Secret Manager,
  or a private repository) and who applies it to new environments.

## Conclusion

Proceed. The data is personal, in public repositories, and the functional need can be
met through the existing template API.
