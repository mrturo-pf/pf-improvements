# Plan: scheduler workload authentication

Date: 2026-12-05

Status: implementation pending; design and authorization required

Level: L

## Coordination gates

- [ ] Open the coordination Issue and add it to the `PF Ecosystem Improvements` Project.
- [ ] Set this improvement's Project queue rank immediately after `IMP-022`; re-rank later items without duplicating rank in this repository.
- [ ] Confirm the dedicated scheduler runtime service account, gateway audience, environments, and owners from GCP inventory.
- [ ] Record whether the current failed request used no authorization, an API key, or an invalid user token using sanitized logs only.

## Contract and policy design

- [ ] Define a typed runner authentication configuration for outbound OIDC, including audience, token source, timeout, and header-conflict rules.
- [ ] Define the gateway workload-token verification contract and operation policy schema.
- [ ] Define the trusted proxy-to-reference system-principal header/context; reject caller-supplied equivalents.
- [ ] Document the exact `reference.sync` allowlist and explicitly deny income, user, and workspace routes.
- [ ] Update service API documentation and the shared Postman contract according to each repository's local rules.

## Implementation

- [ ] Implement short-lived ADC-based OIDC token acquisition in `gcp-scheduler-runner`.
- [ ] Add bounded token caching only if needed; never persist tokens or expose them in execution results, email, or logs.
- [ ] Add workload-principal classification and fail-closed authorization to `pf-svc-gateway-proxy`.
- [ ] Preserve the existing user path, user introspection, status cache, trusted user headers, and cross-user denial behavior.
- [ ] Add reference-service enforcement for the approved system context on `/sync` without introducing user/workspace ownership.
- [ ] Add least-privilege IAM bindings and Secret Manager changes only where inventory proves they are required; do not reuse database-owner identities.

## Validation matrix

- [ ] Runner: valid audience token acquisition and outbound request.
- [ ] Runner: missing ADC, token-mint failure, timeout, and malformed endpoint configuration fail safely.
- [ ] Gateway: missing, malformed, expired, wrong-audience, wrong-issuer, unknown-principal, and insufficient-scope tokens are rejected.
- [ ] Gateway: valid scheduler principal can invoke only `reference.sync`.
- [ ] Gateway: valid user JWT follows user introspection and cannot access workload-only routes unless separately authorized.
- [ ] Gateway: workload requests never emit `X-PF-User-ID`, `X-PF-User-Status`, or user introspection calls.
- [ ] Reference: valid system context succeeds; absent, forged, or user context is rejected for the protected maintenance route.
- [ ] Concurrency/retry test proves repeated sync calls are safe and observable.
- [ ] Postman and integration tests cover positive and negative contract cases without committed credentials.
- [ ] Sanitized logs and metrics prove principal type, operation, request ID, status, and latency without token leakage.

## Delivery order

1. Complete the GCP identity and current-route inventory.
2. Finalize the cross-repository contract and authorization policy.
3. Implement and test the runner and gateway in non-production.
4. Deploy reference-service enforcement before enabling production workload traffic.
5. Validate one manual scheduler run, then one scheduled run, then observe retries and duplicates.
6. Enable the production allowlist with an explicit rollback owner and window.
7. Retire any temporary API-key compatibility path and attach sanitized evidence to the Issue.

## Dependencies

- IMP-022 multi-user workspaces: authentication and ownership boundary; this improvement follows it.
- IMP-009 scheduler OIDC hardening: reuse its scheduler identity and OIDC controls where still applicable.
- IMP-011 API endpoint coverage and Postman automation: contract and negative-case evidence.
- `pf-svc-gateway-proxy`, `pf-svc-reference`, and `gcp-scheduler-runner` local instructions.

## Rollback

Disable only the workload allowlist and scheduler invocation, preserving the gateway's authenticated perimeter. If a temporary compatibility path is required during migration, keep it explicitly scoped, time-bounded, audited, and removable. Never roll back by making `/reference/sync` public or by assigning the job to a human user.
