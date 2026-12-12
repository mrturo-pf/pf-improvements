# Backend invoker cleanup evidence

Date: 2026-12-11
Scope: Cloud Run invoker bindings on `pf-svc-income` and `pf-svc-reference`.

This artifact contains no credentials, tokens, or identity data. It names only service
accounts, which are resource identifiers.

## Why

The ecosystem contract says backends accept only the proxy identity (plus the documented
transitional `pf-svc-income` call to `pf-svc-reference` and each service's deployer for the
smoke test). `pf-svc-income` and `pf-svc-reference` still listed two extra invokers, which gave
a path to the services that bypassed the gateway proxy and therefore its user-context
validation.

## Safety checks before removal (read-only)

- No API Gateway config (all five, including the current one) uses `pf-api-gateway`; every
  config's backend service account is `pf-svc-api-gateway`, and it targets only the proxy.
- No Cloud Run service or job runs as `pf-api-gateway`.
- The Cloud Scheduler jobs use their own OIDC identities; none uses the removed principals.
- The proxy deploy workflow grants `pf-api-gateway` the invoker role only on the proxy service,
  and grants the backends only the proxy runtime identity. The removed bindings are leftovers
  that no workflow re-creates.
- The other principal was a deleted service account (`pf-gateway-proxy`, shown as `deleted:`).

## Change

Removed `roles/run.invoker` on `pf-svc-income` and on `pf-svc-reference` for:

- `serviceAccount:pf-api-gateway`
- `deleted:serviceAccount:pf-gateway-proxy`

The invoker policies were exported before the change.

## Result (read-only)

| Service | Invokers after the change |
| --- | --- |
| `pf-svc-income` | `pf-svc-gateway-proxy`, `pf-svc-income-deployer` |
| `pf-svc-reference` | `pf-svc-gateway-proxy`, `pf-svc-income` (transitional) |
| `pf-svc-user` | `pf-svc-gateway-proxy`, `pf-svc-user-deployer` (unchanged) |

No service has `allUsers` or `allAuthenticatedUsers`. Through API Gateway without credentials,
`/health` returns `200` and `/user/workspaces`, `/income/payroll`, and
`/reference/monetary-units` return `401`.

## Rollback

Re-adding a binding is `gcloud run services add-iam-policy-binding <service> --member=... --role=roles/run.invoker`.
The deleted principal cannot be re-added; nothing used it.

## Not verified

An authenticated request through the gateway after the change was not recorded. The proxy
runtime identity was not touched, so the authenticated path is not expected to change.

## Remaining

Update (2026-12-11): the proxy deploy workflow no longer grants `pf-api-gateway` (`pf-svc-gateway-proxy`
PR #41), so the variable named in the earlier version of this note no longer exists. The existing
`roles/run.invoker` binding for `pf-api-gateway` on the proxy service itself remains; revoking it is
tracked as IMP-035. The `pf-svc-api-gateway` and API Gateway service agent grants are required and stay.
