# Recommendation: scheduler workload authentication

Date: 2026-12-05

Status: proposed; authorization pending

Level: L

Implement a separate workload-authentication strategy for scheduled system operations. Keep human Identity Platform JWTs for user actions and introduce short-lived Google OIDC tokens for approved service principals.

## Approved design direction

1. `gcp-scheduler-runner` runs under a dedicated runtime service account and obtains an OIDC identity token through Application Default Credentials for the configured gateway audience. The token is minted at request time, never stored, and never written to logs.
2. The runner's endpoint configuration supports a typed workload-authentication mode rather than embedding a bearer value in JSON or environment configuration. The mode must reject conflicting caller-supplied `Authorization` headers.
3. `pf-svc-gateway-proxy` verifies the Google token's issuer, audience, expiry, and service-account principal. It selects one of two mutually exclusive paths:
   - **User path:** verified Identity Platform JWT, user introspection, trusted `X-PF-User-ID` propagation.
   - **Workload path:** approved service account and operation policy, no user introspection, no user identity headers.
4. The workload policy allowlists the dedicated scheduler principal for `reference.sync` only. Policy configuration must be explicit, environment-specific, and fail closed when missing.
5. The proxy forwards a trusted system-principal context to `pf-svc-reference` over its existing authenticated backend channel. The reference service accepts it only on `/sync` and only from the proxy's trusted boundary. It must not convert that context into `USR_USER` ownership.
6. API Gateway and Cloud Run IAM remain enforced. Application-level workload authorization is defense in depth and operation scoping, not a replacement for perimeter IAM.

## Authorization model

```text
principal_type = workload
principal = serviceAccount:<dedicated-scheduler-runtime>
audience = configured gateway audience
scope = reference.sync
user_id = absent
workspace_id = absent
```

The service account must not be granted income, user-service, database-owner, secret-administrator, or arbitrary backend permissions. The reference sync must remain idempotent and auditable.

## Rollout and rollback

- First deploy verification and deny-by-default policy support without enabling the workload allowlist.
- Add the scheduler service account and gateway audience configuration in a non-production environment.
- Run a successful sync and negative authorization matrix; confirm logs contain no token material.
- Enable the production `reference.sync` allowlist during an approved window and observe failures, latency, and duplicate-sync behavior.
- Roll back by disabling the workload policy and restoring the prior scheduler route only if that route is still explicitly authorized. Do not restore a human-user token or make the endpoint public.
- Retire any temporary compatibility key after the workload path is proven.

## Cost and operational impact

The design reuses Cloud Scheduler, Cloud Run, API Gateway, and the existing runner. OIDC token minting has negligible incremental cost and avoids an always-on identity service or a new credential store. The main cost is implementation, tests, and a small amount of gateway configuration.

## Explicit non-goals

- No synthetic PF user, default owner, or workspace assignment.
- No broad service-to-service token accepted by every backend.
- No unauthenticated scheduler exception.
- No change to reference-data ownership or `REF_` schema semantics.
- No reopening of IMP-022's approved user/workspace decisions.
