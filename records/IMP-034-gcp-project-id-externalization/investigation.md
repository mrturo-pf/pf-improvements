# Investigation: GCP project id externalization

Date: 2026-12-10

Status: findings recorded; design pending

Level: L

Type: operations / developer-experience

## Scope

Tracked files in all PF repositories that hard-code the production GCP project id.
Discovered during `IMP-031` phase 2. The id is written here as `<GCP_PROJECT_ID>`.

## Trigger

A repository-wide search found the production project id in deployment workflows,
gateway configuration, scripts, tests, and documentation of public repositories.

## Findings

### Facts: functional configuration

| Repository | Location | Use |
| --- | --- | --- |
| `pf-svc-gateway-proxy` | `.github/workflows/deploy.yml:17-27` | `PROJECT_ID`, five service-account emails, Identity Platform audience |
| `pf-svc-income` | `.github/workflows/deploy.yml:116` | Deployer service-account email |
| `pf-svc-reference` | `.github/workflows/deploy.yml:117,122` | Runtime and deployer service-account emails |
| `pf-svc-common` | `gateway/openapi/pf-svc-gateway-proxy.json:19,21` | API Gateway `x-google-issuer` and `x-google-audiences` |
| `pf-base` | `scripts/imp017-api-key-boundary-tests.sh:10,12` | Default `PROJECT_ID` and managed-service name |
| `pf-base` | `scripts/gcp/migrate-pf-svc-reference-secrets.sh:10` | Runtime service-account email |
| `pf-improvements` | `scripts/audit-imp020-secret-access-logs.sh:8` | Default `PROJECT_ID` |

### Facts: non-functional references

| Repository | Location |
| --- | --- |
| `pf-svc-gateway-proxy` | `README.md:25` (example), `tests/test_proxy.py:66` (test value) |
| `pf-db` | `scripts/create_pf_svc_user_runtime_role.sh:19`, `scripts/repair_pf_svc_user_runtime_role.sh:20` (usage comments) |
| `pf-base` | `scripts/local/identity-platform-demo/README.md:7` |
| `pf-improvements` | About 35 evidence lines in `HIST-007` and `IMP-005` through `IMP-023` records |

### Inferences

- A GCP project id is an identifier, not a credential; Google does not treat it as
  secret. The motivation is reducing environment coupling and maintainer
  identification, and preparing for environment separation (`IMP-023`, `IMP-025`).
- Service-account emails derive from the project id and can be composed from one
  variable.
- The API Gateway OpenAPI document needs literal values at deployment time, so it
  needs substitution, not a runtime variable.

### Unknowns requiring a decision

- Organization-level versus repository-level GitHub Actions variables.
- Whether historical evidence keeps the real id.

## Conclusion

Proceed as a staged change. Gateway configuration and deployment workflows carry
outage risk and need non-production validation.
