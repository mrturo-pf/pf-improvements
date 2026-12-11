# Native probes and gateway liveness evidence

Date: 2026-12-11
Scope: Cloud Run startup/liveness probes for the PF services and public proxy liveness
through API Gateway.

This artifact contains no credentials, tokens, identity data, or payloads.

## Change summary

- `pf-svc-common` PR #78 added native HTTP startup and liveness probes on `/health` to the
  reusable deploy workflow; PR #79 re-synchronized the gateway route map with the live
  config before this change was applied.
- `pf-svc-user`, `pf-svc-income`, and `pf-svc-reference` adopted the new workflow pin
  (`pf-svc-user` PR #29, `pf-svc-income` PR #64, `pf-svc-reference` PR #39).
- `pf-svc-gateway-proxy` deploys with its own command and added the same probes in PR #40.

Probe values (all four services): startup `GET /health` port 8080, period 5 s, timeout 3 s,
24 failures (up to 120 s); liveness `GET /health` port 8080, period 30 s, timeout 5 s,
5 failures (about 150 s of continuous failure before a restart). Probes bypass IAM, so the
services remain `--no-allow-unauthenticated`.

## Deployed state (read-only `gcloud run services describe`)

| Service | Revision | Traffic | Ready | Startup probe | Liveness probe |
|---|---|---|---|---|---|
| `pf-svc-reference` | `00042-bwd` | 100% | True | HTTP `/health` | HTTP `/health` |
| `pf-svc-income` | `00076-lzr` | 100% | True | HTTP `/health` | HTTP `/health` |
| `pf-svc-user` | `00012-7w2` | 100% | True | HTTP `/health` | HTTP `/health` |
| `pf-svc-gateway-proxy` | `00037-k9r` | 100% | True | HTTP `/health` | HTTP `/health` |

Before the change every service only had Cloud Run's default TCP startup probe on port 8080
and no liveness probe. The `Deploy to Cloud Run` run on `main` completed successfully for
`pf-svc-reference` and `pf-svc-income`.

## Backend invocation

`pf-svc-user`, `pf-svc-income`, and `pf-svc-reference` have only service-account invokers
(no `allUsers`/`allAuthenticatedUsers`). Backend `/health` handlers need no end-user JWT.

## API Gateway

The gateway `pf-svc` was updated to config `full-proxy-pf-svc-api-20261211-health`, created
from the merged route map with the same backend service account as the previous config. The
previous config (`full-proxy-pf-svc-api-20261203-no-v1-auth`) remains available for rollback.
The route map differs from the previous live config by exactly three paths: `GET /health`
added, `/reference/health` and `/income/health` removed.

| Request (no credentials) | Result |
|---|---|
| `GET /health` | `200`, proxy liveness body only |
| `GET /user/workspaces` | `401` (JWT enforced by the gateway) |
| `GET /income/payroll` | `401` (rejected by the proxy) |
| `GET /reference/monetary-units` | `401` (rejected by the proxy) |
| `GET /income/health` | `404` (not published) |
| `GET /reference/health` | `404` (not published) |

## Related IAM change

The newer smoke-test step mints its identity token by impersonating the deployer service
account, which requires `roles/iam.serviceAccountTokenCreator` on itself.
`pf-svc-income-deployer` lacked it and was granted it; `pf-svc-user-deployer` and
`pf-svc-reference-deployer` already had it.

## Observation outside this check (not changed)

`pf-svc-income` and `pf-svc-reference` still list invokers beyond the proxy identity: the
API Gateway service account `pf-api-gateway`, and a deleted service account
(`deleted:serviceAccount:pf-gateway-proxy`). The ecosystem contract says backends accept
only the proxy identity (the `pf-svc-income` invoker on `pf-svc-reference` is the documented
transitional exception). This is an IAM cleanup candidate and is not part of this check.
