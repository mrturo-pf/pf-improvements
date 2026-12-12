# Recommendation: scheduler workload authentication

Date: 2026-12-05

Revised: 2026-12-12 (after the intake review and the owner decisions in the brief)

Status: approved by the owner on 2026-12-12 with the product and technical conditions below; Phase A may start, Phase B is blocked until its conditions are met (see the plan change log)

Product-review: APPROVED WITH CONDITIONS (pf-product-owner, 2026-12-12) — Phase A may start; Phase B blocked on conditions 1-3 (contract section with option a/b decision and light product check; named rollback revision and command; plan delivery order aligned with recommendation); follow-ups 4-7.

Tech-review: APPROVED WITH CONDITIONS — pf-tech-lead, 2026-12-12, recommendation gate. Phase A may start now, in parallel with IMP-042. Phase B is blocked on C1 (complete contract incl. issuer forms, non-enumerating 401/403, fail-closed config, /sync-only reference check, policy encoding), C2 (proxy revision, rollback and restore-to-latest commands, and pinned-traffic effect recorded before the B1 deploy), C3 (IMP-042 merged), C4 (reference validation row consistent with A3), and C5 (operational inventory, B1 evidence, local matrix) before enabling. Follow-ups: C6, C7. The conditions are listed in the plan's change log.

Level: L

Implement a separate workload-authentication strategy for scheduled system operations. Keep human Identity Platform JWTs for user actions and introduce short-lived Google OIDC tokens for approved service principals. The contract is designed once (Phase A) and is the only source of principals and scopes for `IMP-045` and `IMP-046`.

## Design direction

1. `gcp-scheduler-runner` runs under a named runtime service account and mints a Google ID token at request time (metadata server or ADC) for the dedicated workload audience. The token is never stored or logged. It is minted only for endpoints configured as PF workload endpoints; the non-PF endpoint the shared runner also calls gets no token. The runner account receives no `run.invoker` grant.
2. The runner's endpoint configuration uses a typed workload-authentication mode, not a bearer value in JSON or environment configuration, and rejects a conflicting `Authorization` header.
3. `pf-svc-gateway-proxy` routes a token to exactly one verifier by issuer, in `forward` before `_user_context`: `securetoken.google.com/<project>` goes to the user path, `accounts.google.com` goes to the workload path, anything else is `401`. There is no fallback between paths, and the workload path never calls introspection or emits user headers.
4. Workload verification uses `verify_oauth2_token` with a dedicated `WORKLOAD_AUDIENCE` that differs from every Cloud Run URL (including the proxy `jwt_audience`), requires `email_verified`, and allowlists by service-account email and unique ID. The gateway service account is never allowlisted: when a caller sends no token, `Authorization` carries the gateway's own Google token, and the distinct audience makes it fail.
5. The policy is explicit, environment-specific, and deny by default: missing, empty, or malformed means all workload traffic is denied. It matches exact method, service, and path after the prefix (no trailing slash, `//`, encoded separators, `HEAD`/`OPTIONS` variants). `/income/*` and `/user/*` are always denied for workloads. An invalid token is `401`; a valid principal without the scope is `403`, and the body never reveals the allowlist.
6. Scope catalog: `reference.sync` (enabled by this item), `reference.export` (every `/reference/exports/*` route; enabled by `IMP-045`), `reference.write` (the refresh routes; `IMP-046`). Only `reference.sync` is allowlisted in this item.
7. Users are unchanged: `/sync` accepts an ACTIVE user as today or a workload with `reference.sync`. No route is workload-only in this item; `IMP-046` removes user write access.
8. New principal and scope headers toward backends stay out of the proxy's forwarded-header list, with a test.
9. Reference, decided in the contract: **(a)** reference verifies the inbound Google token comes from the proxy runtime service account before honoring the workload context (preferred if small), or **(b)** reference enforces nothing, the IAM-only boundary is recorded as residual risk, and the enforcement moves to `IMP-046`. Presence of a header alone never counts.
10. API Gateway and Cloud Run IAM stay enforced. No route-map change: verification lives in the proxy because the gateway forwards the caller's `Authorization` in `X-Forwarded-Authorization` on these unsecured routes (documented ESPv2 behavior, not live-verified).

## Authorization model

```text
principal_type = workload
principal = serviceAccount:<named-scheduler-runtime> (email and unique id)
audience = dedicated workload audience
scope = reference.sync
user_id = absent
workspace_id = absent
```

The service account is not granted income, user-service, database-owner, secret-administrator, or arbitrary backend permissions.

## Rollout and rollback

There is no non-production environment (deferred by the owner in `IMP-021`), so confidence comes from a local negative matrix and a deny-by-default first deploy.

1. Proxy with an empty policy; run the B1 checks.
2. Reference, only with option (a).
3. Runner, with minting behind typed per-endpoint configuration; the PF endpoint gets `403` until enabled.
4. A separate proxy PR enables the `reference.sync` allowlist.
5. One manual run, then one scheduled run, then the B3 data check.

The proxy deploy uses `--set-env-vars`, so a manual `gcloud run services update` is overwritten by the next merge. Rollback is reverting the enabling PR, or shifting traffic to a named previous revision; the plan records the revision and the exact command, and what the next merge does to pinned traffic (not yet verified). Never roll back by using a human token, restoring `X-API-Key`, or making the endpoint public.

## Data finding

`POST /sync` has no cursor: it requests a fixed window from today back 365 days by default (12 months for monthly series), fetching only missing dates plus same-day rows and 35 forward days of UF. A gap of days or weeks is covered by the normal run; a gap older than the window needs an explicit `lookback_days`. Re-runs are row-idempotent (unique constraints and upsert) but re-fetch same-day dates. Evidence of B3 is a data count, not a `200`.

## Cost and operational impact

Close to $0 a month: OIDC minting is free and there are no new services, secrets, or idle infrastructure. Effort is about 1-2 days for Phase A and 3-5 days for Phase B. The main operational risk is the proxy deploy, which every user request crosses; B1 and the revision rollback cover it. Runner timeout (60 s) versus the 300 s gateway deadline can make retries overlap, so Phase A sets it from a measured worst case.

## Follow-ups (not blockers)

- `pf-svc-reference`: a stateful double-run test and an older-gap test; fix `docs/api.md` on `lookback_days`.
- Runner: no retry on `401`/`403`; send a UUIDv4 `X-Request-ID`; remove the retired `X-API-Key` setting on the sync endpoint.
- `IMP-025`: replace the runner deploy JSON key with workload identity federation before the user allowlist widens.
- `IMP-037`: the `X-API-Key` leftover in the route map.

## Explicit non-goals

- No synthetic PF user, default owner, or workspace assignment.
- No broad service-to-service token accepted by every backend.
- No unauthenticated scheduler exception.
- No change to reference-data ownership or `REF_` schema semantics.
- No reopening of IMP-021's approved user/workspace decisions.
