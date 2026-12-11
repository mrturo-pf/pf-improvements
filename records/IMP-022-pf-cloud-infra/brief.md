# Brief: centralized GCP infrastructure with Terraform

Date: 2026-12-03  
Status: proposed design baseline; implementation pending  
Level: L  
Scope: create `pf-cloud-infra` as the centralized infrastructure-as-code repository for the PF ecosystem, using Terraform with the Google provider and a remote GCS backend.

## Objective

Establish one reviewed and auditable source of truth for shared PF cloud infrastructure without moving application code, database migrations, or service behavior out of their owning repositories. The initial target is GCP project `coreassistant-474022`, with environment separation and a safe path toward production automation.

## Required outcomes

1. Create the independent `pf-cloud-infra` repository with local implementation guidance.
2. Manage GCP infrastructure declaratively with Terraform and the official Google provider.
3. Store Terraform state remotely in a dedicated, versioned, access-controlled GCS bucket.
4. Use Workload Identity Federation or an equivalent keyless identity for CI; do not commit service-account keys.
5. Centralize Cloud Run, Cloud Run Jobs, Cloud Scheduler, Artifact Registry, IAM, required APIs, Secret Manager references, API Gateway, and shared runtime configuration.
6. Keep service code, database schema/migrations, API contracts, and business authorization in their existing owning repositories.
7. Model deployment dependencies and rollback boundaries for `pf-db`, `pf-svc-user`, `pf-svc-gateway-proxy`, `pf-svc-income`, and `pf-svc-reference`.
8. Preserve the verified security decision that `containerscanning.googleapis.com` is disabled while `containeranalysis.googleapis.com` remains available for general Container Analysis metadata.
9. Require reviewed `terraform plan` output and an explicit approval gate before production apply.

## Non-objectives

- Do not move application source code or Dockerfiles into `pf-cloud-infra`.
- Do not move Alembic migrations, income backfills, or service-owned database behavior into Terraform.
- Do not store secret values, credentials, tokens, connection strings, or production payloads in Git or Terraform variables.
- Do not grant broad owner/editor permissions to Terraform or runtime service accounts.
- Do not enable vulnerability scanning or unrelated GCP APIs implicitly.
- Do not use Terraform to hide or reorder database migration and data-backfill gates.
- Do not introduce multi-cloud abstractions before a concrete requirement exists.

## Acceptance criteria

1. `pf-cloud-infra` has documented ownership, repository boundaries, contribution rules, and environment promotion rules.
2. Terraform initializes against a remote GCS backend with separate state prefixes or buckets for each environment.
3. CI authenticates without long-lived service-account keys and produces a reviewable plan for pull requests.
4. Production apply requires explicit approval and uses a least-privilege deploy identity.
5. Required GCP APIs, Artifact Registry repositories, Cloud Run services/jobs, Scheduler jobs, IAM bindings, and Secret Manager references are represented or explicitly documented as external prerequisites.
6. Cloud Run service-to-service invocation is restricted to approved identities and does not accidentally expose private backends.
7. The infrastructure configuration represents the IMP-021 rollout modes and ordering without silently switching income to `USER_ONLY` before the data gates pass.
8. Terraform validation detects drift or policy violations for forbidden APIs, public backend invocation, missing state protection, and excessive IAM.
9. Destroy, rollback, and import behavior are documented and tested in a non-production project.
10. Sanitized evidence proves the plan/apply workflow, remote state protection, IAM boundaries, and environment isolation.
