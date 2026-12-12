# Brief: proxy legacy invoker cleanup

Date: 2026-12-11

Status: proposed; authorization pending

Level: M

Type: security

Scope: Remove the stale `roles/run.invoker` binding for the legacy `pf-api-gateway` service account on the `pf-svc-gateway-proxy` Cloud Run service, now that no API Gateway config, Cloud Run service, or Scheduler job uses it.

## Objective

Remove the stale `roles/run.invoker` binding for the legacy `pf-api-gateway` service account on the `pf-svc-gateway-proxy` Cloud Run service, now that no API Gateway config, Cloud Run service, or Scheduler job uses it.

## Non-objectives

- No change to the API Gateway service account (`pf-svc-api-gateway`), the API Gateway service agent, or the proxy runtime identity.
- No new service accounts or roles.

## Affected repositories

`pf-svc-gateway-proxy`

## Current behavior

- The `pf-svc-gateway-proxy` Cloud Run service lists four invokers: `pf-api-gateway`, `pf-svc-api-gateway`, its own runtime identity, and the API Gateway service agent.
- Every API Gateway config of gateway `pf-svc` authenticates to the proxy with `pf-svc-api-gateway`; no config uses `pf-api-gateway`. No Cloud Run service, job, or Scheduler job runs as it.
- The proxy deploy workflow stopped granting it (`pf-svc-gateway-proxy` PR #41), but the existing binding on the service remains.
- The same stale binding was already removed from `pf-svc-income` and `pf-svc-reference` (IMP-021 evidence `iam-invokers-cleanup-2026-12-11.md`).

Discovered in: `records/IMP-021-multi-user-workspaces/evidence/iam-invokers-cleanup-2026-12-11.md (Remaining)`.

## Constraints

- Verify again that nothing uses the account before revoking; keep the rollback command ready.
- The deleted-principal bindings cannot be restored; the revocation must not touch the other three invokers.

## Acceptance criteria

1. `pf-api-gateway` no longer holds `roles/run.invoker` on the proxy service.
2. The gateway still serves `/health` (`200`) and an authenticated request through it succeeds.
3. Sanitized evidence records the checks before, the change, and the rollback command.
