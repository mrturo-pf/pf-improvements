# Brief: GCP project id externalization

Date: 2026-12-10

Status: proposed; authorization pending

Level: L

Type: operations / developer-experience

Scope: replace hard-coded GCP project ids in PF repositories with configuration
supplied at deployment or execution time.

## Objective

Workflows, gateway configuration, and scripts read the project id from configuration
(GitHub Actions variables or environment variables). Tests and examples use a
placeholder value.

## Non-objectives

- No change to GCP resources, IAM bindings, service-account names, or regions.
- No new environments; this prepares for them (`IMP-022`, `IMP-024`).
- No git history rewrite.

## Affected repositories

`pf-base`, `pf-svc-gateway-proxy`, `pf-svc-income`, `pf-svc-reference`,
`pf-svc-common`, `pf-db`, and `pf-improvements`.

## Current behavior

See [`investigation.md`](investigation.md).

## Constraints

- Deployments must keep targeting the same project with identical resolved values.
- A missing variable must fail the workflow or script explicitly; no silent default.
- The gateway issuer and audience must resolve to the same values as today.

## Acceptance criteria

1. No deployment workflow, gateway configuration, or script hard-codes the project id.
2. Workflows read `vars.GCP_PROJECT_ID` and compose service-account emails from it.
3. The gateway OpenAPI document uses a placeholder substituted during deployment, and
   the deployed configuration is byte-equivalent for issuer and audience.
4. Scripts require `PROJECT_ID` or `GCP_PROJECT_ID` and fail clearly when it is absent.
5. Tests and examples use a placeholder such as `example-project`.
6. One deployment per affected service succeeds after the change, with a health check.

## Testing expectations

Service test suites pass with placeholder values. Each workflow change is validated
by a successful deployment or a dry run that prints the resolved, non-secret values.

## Cost and operational questions

No cloud cost. Decide organization-level versus repository-level variables.
