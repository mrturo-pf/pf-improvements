# Brief: pf-sheets workload authentication

Date: 2026-12-12

Status: proposed; authorization pending

Level: L

Type: security

Scope: Restore the spreadsheet macro's access to `pf-svc-reference` by authenticating it as an approved workload principal with a scoped permission, now that the `X-API-Key` mechanism is retired.

## Objective

Let the `pf-sheets` macro call the reference export through the gateway as a first-class workload identity limited to the export operation, without a user JWT and without reviving `X-API-Key`.

## Non-objectives

- No return of `X-API-Key` or `PF_SVC_API_KEY`.
- No impersonation of a user and no assignment of reference data to a user or workspace.
- No new product-facing command.
- The principal model and scopes are defined by `IMP-029`; this item consumes them. The contract is `records/IMP-029-scheduler-workload-authentication/contract.md`; this item enables and enforces `reference.export` and does not define a principal or scope of its own.

## Affected repositories

`pf-sheets`, `pf-postman`; consumes the principal enforced by `pf-svc-gateway-proxy` and `pf-svc-reference` under `IMP-029`.

## Current behavior

- **Verified in the code (read-only technical review, 2026-12-12):** the macro calls `POST {PF_SVC_REFERENCE_BASE_URL}/exports/financial-data` and sends only `X-API-Key` (`modules/pf-sheets/src/infrastructure/index.js:18-25`, `:37-46`). It sends no `Authorization` header.
- `pf-svc-reference` declares `X-API-Key` retired (`modules/pf-svc-reference/docs/api.md:36-46`); the proxy requires an Identity Platform token on every proxied route (`modules/pf-svc-gateway-proxy/src/pf_svc_gateway_proxy/main.py:92-126`). The `pf-sheets` documentation still describes the old mechanism.
- The failure does not break the macro: it reads the Drive CSV regardless, so the sheet keeps stale data and shows an "API: Failed" notice.
- **Not verified (needs live evidence):** the value of `PF_SVC_REFERENCE_BASE_URL`, the Apps Script logs, and whether a time-based trigger exists.

## Constraints

- Decide whether the stop-all route `POST /reference/exports/jobs/stop` gets its own scope (for example `reference.export.stop`); the macro does not need it (`IMP-029` contract, O6).
- Depends on the `IMP-029` design: do not choose a principal type or scope independently.
- Owner decision (2026-12-12): the macro authenticates as a workload, not as a user.
- Calls must go through the API Gateway, never a direct Cloud Run URL.
- No secrets in git; the credential is stored outside the repository.

## Acceptance criteria

1. The macro refreshes the sheet from `pf-svc-reference` through the gateway using the workload identity, and a run with valid credentials succeeds end to end.
2. That identity can call only the export operation; a call to any other business endpoint is denied.
3. A call without valid credentials is denied and the macro reports the failure clearly.
4. `pf-sheets` `docs/api.md` and `docs/getting-started.md`, and the Postman assets, describe the new mechanism and no longer mention `X-API-Key`.
