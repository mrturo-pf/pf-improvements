# Investigation: scheduler workload authentication

Date: 2026-12-05

Status: proposed; implementation pending

Level: L

## Finding

The failure is consistent with the current post-IMP-021 authentication boundary. `pf-svc-gateway-proxy` receives a request without a valid Identity Platform user JWT, enters `_user_context`, and returns `401 {"detail":"Invalid user authentication."}` when the presented authorization value is absent, malformed, or not a Firebase/Identity Platform token. A reference sync is a system maintenance operation and has no legitimate human user actor.

The protected `/execute` route in `gcp-scheduler-runner` is already documented as receiving Cloud Scheduler OIDC through Cloud Run IAM. That authenticates the scheduler to the runner only. The runner's `EndpointConfig` forwards configured headers with `requests`; it does not mint an outbound Google identity token. Therefore inbound scheduler authentication is not transitively valid for the gateway call.

The gateway currently performs user-context resolution before forwarding every backend request. Its user path validates Identity Platform claims and calls `pf-svc-user` introspection. It has no separate workload-principal branch. The result is a category error: an application call is evaluated as a user call.

## Current boundary

```text
Cloud Scheduler --OIDC--> gcp-scheduler-runner --configured headers--> API Gateway
    --> pf-svc-gateway-proxy --expects Identity Platform user JWT--> pf-svc-reference /sync
```

The missing boundary is the runner's short-lived, audience-bound workload token and the gateway's explicit policy for that principal. A static API key is not an adequate substitute: it does not provide service-account identity, audience binding, or clean revocation/attribution, and IMP-021 already treats arbitrary API keys as incompatible with the authenticated business flow.

## Recommended target boundary

```text
Cloud Scheduler --OIDC--> gcp-scheduler-runner
    --ADC short-lived OIDC, audience=approved gateway audience-->
API Gateway / pf-svc-gateway-proxy
    --workload policy: scheduler identity + reference.sync scope-->
pf-svc-reference /sync
```

The gateway should classify the verified Google workload token before user processing. Only a specifically configured service account and audience may enter the workload path. The path should authorize an operation such as `reference.sync`, forward a trusted system-principal context, and omit all user headers. The reference service should accept the forwarded system context only from the authenticated proxy/Cloud Run boundary and only for the sync route.

## Security invariants

- Never use the legacy owner's user JWT, email, UID, or a synthetic UID for scheduled work.
- Never let a caller supply `X-PF-User-ID`, a user email, or a workspace ID as workload identity.
- Never allow a workload token to access income endpoints or user/workspace administration.
- Validate issuer, audience, expiry, subject/service-account identity, and configured operation scope.
- Keep service accounts dedicated and least-privileged; separate Scheduler invocation, runner runtime, proxy runtime, and backend runtime identities where practical.
- Log principal type, operation, request ID, and outcome, but never token values or raw authorization headers.

## Alternatives considered

### A. Reuse a human Identity Platform user

Rejected. It violates non-repudiation and user ownership semantics, couples operations to a person's lifecycle, and risks attributing system work to the wrong owner.

### B. Add a permanent API key to the runner

Rejected as the primary strategy. It provides no workload identity and expands secret distribution. A temporary compatibility key may remain only behind an explicit, time-bounded migration control if required by the gateway contract. *(Superseded 2026-12-12: `X-API-Key` is retired and the recommendation allows no compatibility key.)*

### C. Bypass the gateway and invoke the reference service directly

Rejected. It bypasses the ecosystem's routing, authorization, request correlation, and operational boundary.

### D. Add a special unauthenticated `/sync` route

Rejected. A route that is merely hidden by URL or scheduler configuration is not authentication.

## Evidence reviewed

- `gcp-scheduler-runner/README.md` documents Cloud Run IAM/OIDC for `/execute` but not outbound workload authentication.
- `gcp-scheduler-runner/src/http_executor.py` sends configured headers and does not mint Google tokens.
- `pf-svc-gateway-proxy/src/pf_svc_gateway_proxy/main.py` validates forwarded authorization as Identity Platform user authentication and calls user introspection.
- `pf-svc-reference/src/rates/interfaces/api/routes/sync.py` exposes the maintenance operation without a user ownership requirement.
- IMP-021 requires authenticated business traffic but explicitly says authentication does not imply a user/workspace relationship in every domain.
