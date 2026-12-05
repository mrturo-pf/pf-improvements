# Brief: scheduler workload authentication

Date: 2026-12-05

Status: proposed design; authorization pending

Level: L

Type: security / api/contract / operations

Scope: authenticate scheduled service-to-service calls from `gcp-scheduler-runner` through `pf-svc-gateway-proxy` to protected reference maintenance endpoints, without impersonating a PF user.

## Trigger and observed failure

A scheduled execution reported the following sanitized event:

```text
POST https://pf-svc-88uq0qjn.uc.gateway.dev/reference/sync
HTTP 401
{"detail":"Invalid user authentication."}
attempts=3
observed_at=2026-12-05T04:32:49Z
```

The timestamp and URL identify the operational symptom; no credential, token, raw payload, or personal data is stored here.

## Objective

Provide a first-class workload identity for scheduled operations. A scheduler-triggered sync must be authorized as an approved application principal, scoped to the exact maintenance operation, and must not require a human Identity Platform JWT or assign reference data to a user/workspace.

## Affected repositories

- `gcp-scheduler-runner`
- `pf-svc-gateway-proxy`
- `pf-svc-reference`
- `pf-postman` for contract coverage
- GCP Scheduler/API Gateway/Cloud Run IAM configuration

## Acceptance criteria

1. The runner obtains a short-lived Google OIDC identity token through its runtime service account; no static bearer token or API key is committed or logged.
2. The gateway distinguishes approved workload authentication from Identity Platform user authentication and fails closed for unknown principals.
3. `POST /reference/sync` accepts a workload principal only when its service-account identity, audience, and operation scope are allowlisted.
4. Workload requests do not receive `X-PF-User-ID`, do not invoke user introspection, and do not create or mutate `USR_` records.
5. User-authenticated behavior and cross-user authorization remain unchanged.
6. Retries do not repeat non-idempotent operations unless the endpoint contract explicitly declares idempotency; reference sync remains idempotent and observable.
7. Tests cover missing, malformed, expired, wrong-audience, wrong-principal, insufficient-scope, valid-workload, and valid-user cases.
8. A staged rollout and rollback path are documented, with sanitized evidence and no credentials in artifacts.

## Queue placement

This improvement must be placed immediately after `IMP-022` in the GitHub Project numeric queue rank. The Project remains the source of truth for the live rank; the rank is intentionally not duplicated as repository task state.
