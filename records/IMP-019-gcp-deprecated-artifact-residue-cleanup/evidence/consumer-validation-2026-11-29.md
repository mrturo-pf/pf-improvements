# IMP-019 consumer validation checkpoint — 2026-11-29

## Completed validation

- Gateway `/reference/health` returned `200`.
- Gateway `/income/health` returned `200`.
- Protected routes without an API key returned `401`.
- Postman integration runner dry-run completed successfully and confirmed the intended
  local workflow boundary.
- `pf-sheets` Jest suite passed:
  - 6 suites;
  - 100 tests.

## Authenticated validation

The canonical Postman GCP smoke workflow completed successfully:

```text
Run: 46326504215
Repository: mrturo-pf/pf-postman
Target: API Gateway /reference and /income routes
Result: success
```

The first attempted run used direct Cloud Run URLs and correctly returned `403`; it was
not treated as a service failure. The successful run used the public Gateway prefixes and
validated the canonical `PF_SVC_API_KEY` contract without exposing the key in logs or
this repository.

## Deferred coverage

A live Apps Script `updateExchangeRates` attempt was made with the authorized local
`clasp` configuration. Remote project content and deployments were readable, but every
`clasp run` invocation returned a storage `NOT_FOUND` server error, including a read-only
`GET_CLP` call. The Apps Script API was then enabled in GCP project `coreassistant-474022`,
but the execution error persisted. The operator reauthorized `clasp` with Apps Script
project/deployment scopes, a test deployment for version 51 was created and then removed,
and `clasp run` still returned `storage NOT_FOUND`. No export result or sheet mutation was
recorded. This indicates an Apps Script execution/storage issue beyond local OAuth scopes,
not evidence of a data-path success or failure. The Sheets unit suite remains green.

## Result

The public authentication boundary, authenticated Postman smoke flow, and local Sheets
contract tests are healthy. Only the live Sheets/Drive export and Secret Manager
Data Access log review remain outside this execution environment.
