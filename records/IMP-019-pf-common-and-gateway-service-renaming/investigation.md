# Investigation: shared repository service-name normalization

Date: 2026-11-27  
Status: completed  
Level: L  
Scope: PF workspace repository identities and active references.

## Finding

The workspace currently contains these clean, independently tracked repositories:

| Local path | Remote | Proposed path | Role |
|---|---|---|---|
| `modules/pf-common` | `github.com/mrturo-pf/pf-common.git` | `modules/pf-svc-common` | shared Make targets and infrastructure helpers |
| `modules/pf-gateway-proxy` | `github.com/mrturo-pf/pf-gateway-proxy.git` | `modules/pf-svc-gateway-proxy` | scale-to-zero routing facade |

Both repositories are on `main`, aligned with `origin/main`, and currently have clean
working trees. The root workspace map, local AGENTS guidance, architecture sources, and
generated diagrams contain the current names. The gateway repository also uses its name
in README text, Python project metadata, and the FastAPI title/health response.

## Reference surfaces to audit during implementation

- GitHub repository names and redirects.
- Local directory names and each repository's `origin` URL.
- Root `AGENTS.md`, `README.md`, `modules/INDEX.json`, workspace scripts and workspace
  metadata.
- `architecture/base.json`, `architecture/index.html`, `architecture/README.md`, and
  generated HTML artifacts.
- Shared Makefile includes and consumer documentation in `pf-svc-income`,
  `pf-svc-reference`, and `pf-sheets`.
- Gateway README, `pyproject.toml`, package metadata, FastAPI title/health response,
  container/deployment configuration, OpenAPI configuration, CI and release workflows.
- Improvement records: classify historical references before changing them.

## Compatibility risk

The repository name, Python distribution name, import package name, Cloud Run service name,
API Gateway backend address, and human-facing service label are different namespaces.
They must not be renamed through one blind global replacement. In particular,
`pf_gateway_proxy` is an import/package identifier and may remain unchanged even if the
repository becomes `pf-svc-gateway-proxy`; changing it would be a separate code/API
migration.

Likewise, `pf-common` is a repository/tooling identity, while shared Make targets may be
referenced through relative paths or downloaded repository URLs. Every consumer must be
identified before changing the path.

## Evidence boundaries

Historical improvement records and old deployment evidence may retain the former names
when they describe the former repository or deployed resource. Active maps, links,
remotes, and current architecture metadata must use the proposed names after migration.
The implementation must produce before/after inventories and a classified residual list.

## Full infrastructure-renaming scope

The repository rename is complete, but the runtime infrastructure still uses the former
identity. Current observed dependencies are:

| Surface | Current identity | Target identity |
|---|---|---|
| GitHub repository | `mrturo-pf/pf-svc-gateway-proxy` | unchanged |
| Python distribution | `pf-svc-gateway-proxy` | unchanged |
| Python import package | `pf_svc_gateway_proxy` | unchanged |
| Cloud Run service | `pf-gateway-proxy` | `pf-svc` (required to produce the requested `https://pf-svc-<generated-suffix>...` URL) |
| Cloud Run URL | `https://pf-gateway-proxy-<suffix>.us-central1.run.app` | `https://pf-svc-<generated-suffix>.us-central1.run.app` |
| Runtime service account | `pf-gateway-proxy@...` | `pf-svc-gateway-proxy@...` |
| Builder service account | `pf-gateway-proxy-builder@...` | `pf-svc-gateway-proxy-builder@...` |
| Deployer service account | `pf-gateway-proxy-deployer@...` | `pf-svc-gateway-proxy-deployer@...` |
| Deployment concurrency group | `pf-gateway-proxy-production` | `pf-svc-gateway-proxy-production` |
| API Gateway backend address | old Cloud Run URL | new Cloud Run URL |
| WIF repository attribute | `mrturo-pf/pf-gateway-proxy` | `mrturo-pf/pf-svc-gateway-proxy` |

The target Cloud Run service name must be confirmed as `pf-svc` because Cloud Run uses
that name as the URL prefix. Its generated URL is expected to be
`https://pf-svc-<generated-suffix>.us-central1.run.app`. The implementation must capture
the actual URL returned by `gcloud run services describe`, then update every API
Gateway/OpenAPI backend address from the old URL to that exact value.

## Required infrastructure changes

1. Provision the new Cloud Run service in parallel; do not delete the old service first.
2. Create or migrate runtime, builder, and deployer service accounts with least privilege.
3. Add the new GitHub repository principal to Workload Identity Federation and verify
   deploy authentication before removing the old principal.
4. Grant the API Gateway runtime identity `roles/run.invoker` on the new Cloud Run service.
5. Update all API Gateway/OpenAPI `x-google-backend.address` and audience values.
6. Deploy a new API Gateway configuration and verify keyless health and API-key business
   routes.
7. Update the gateway workflow to deploy `pf-svc-gateway-proxy` and use the new identities.
8. Perform a controlled cutover, retain the old service for rollback, observe, then remove
   old resources only after explicit rollback-window approval.

## Critical compatibility constraints

- `/health`, `/reference/{path}`, and `/income/{path}` must not change.
- Backend `REFERENCE_URL` and `INCOME_URL` remain the existing service URLs.
- API Gateway API-key behavior and `X-Request-ID` propagation must remain unchanged.
- Old and new services must not receive conflicting production traffic during the cutover.
- Old service accounts and WIF bindings remain until the rollback window closes.
- Postman keeps the existing `PF_GATEWAY_API_KEY_*` secret names unless a separate secret
  migration is approved.

## Implementation checkpoint — 2026-11-28

Completed:

- Created the new runtime, builder, deployer and API Gateway backend-auth service accounts.
- Added the new repository to WIF and updated the provider condition.
- Deployed Cloud Run service `pf-svc` at:
  `https://pf-svc-yqd4p7fzaa-uc.a.run.app`.
- Verified the backend-auth identity can call `/health` directly from the authorized
  GitHub Actions workflow.
- Updated the OpenAPI backend addresses and created API Gateway configs
  `full-proxy-pf-svc-20261128`, `full-proxy-pf-svc-20261128b`, and
  `full-proxy-pf-svc-20261128c` while diagnosing the auth path.

Blocked/corrective action:

- Public API Gateway requests through the new config returned `403` with
  `www-authenticate: Bearer error="insufficient_scope"`.
- The gateway was rolled back to `full-proxy-headers-20261122`.
- Production health validation after rollback passed:
  `/reference/health` = 200 and `/income/health` = 200.
- The old Cloud Run service and old public backend remain the active rollback path.

The cutover must not resume until the API Gateway-to-Cloud Run backend-auth chain is
validated end to end. The new `pf-svc` service remains deployed but receives no public
API Gateway traffic.
