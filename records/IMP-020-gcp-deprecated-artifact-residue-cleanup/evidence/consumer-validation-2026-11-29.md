# IMP-020 consumer validation checkpoint — 2026-11-29

## Completed validation

- Gateway `/reference/health` returned `200`.
- Gateway `/income/health` returned `200`.
- Protected routes without an API key returned `401`.
- Postman integration runner dry-run completed successfully and confirmed the intended
  local workflow boundary.
- `pf-sheets` Jest suite passed:
  - 6 suites;
  - 100 tests.

## Deferred authenticated coverage

The local Postman environment has no API-key value, and no credential was copied or
requested for this record. Therefore authenticated production Postman requests and a
live Sheets/Drive export were not executed here.

This is not evidence of a runtime failure. It is a credential-boundary limitation. The
remaining smoke test must run from an approved operator environment using existing local
credential resolution, without storing the key or payload in Git.

## Result

The public authentication boundary and local Sheets contract tests are healthy. Only the
credentialed consumer smoke flow remains for IMP-020 closure evidence.
