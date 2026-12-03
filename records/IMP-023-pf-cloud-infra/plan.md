# Plan: centralized GCP infrastructure with Terraform

Date: 2026-12-03  
Status: implementation pending; design and authorization required  
Level: L

## 1. Intake, ownership, and repository

- [ ] Open the coordination Issue and add it to the `PF Ecosystem Improvements` Project.
- [ ] Create the independent `pf-cloud-infra` repository with English documentation and a local `AGENTS.md`.
- [ ] Define repository ownership, reviewers, CODEOWNERS, branch protection, and production approval authority.
- [ ] Document the boundary between `pf-cloud-infra`, `pf-base`, `pf-db`, service repositories, and `pf-postman`.
- [ ] Record affected repositories, GCP projects, dependencies, and the first implementation milestone in the Issue.
- [ ] Define the supported Terraform and Google provider version policy.
- [ ] Define the supported environments and promotion order: `dev`, optional `staging`, then `prod`.

## 2. Read-only GCP inventory

- [ ] Confirm the target GCP project explicitly with `gcloud projects describe`; never infer it from local configuration.
- [ ] Inventory enabled APIs, Artifact Registry repositories, Cloud Run services/revisions, Jobs, Scheduler jobs, API Gateway resources, service accounts, IAM bindings, Secret Manager metadata, and state buckets.
- [ ] Identify resources that already exist and decide whether each will be imported, recreated, or remain external.
- [ ] Inventory current public/private ingress and service-to-service invoker bindings.
- [ ] Confirm whether legacy Container Registry resources exist; do not assume Artifact Registry and Container Registry are interchangeable.
- [ ] Record sanitized inventory evidence without credentials, tokens, state files, or raw payloads.
- [ ] Identify resource owners and migration risks before adding Terraform management.

## 3. Bootstrap and remote state

- [ ] Design the bootstrap path for the GCS state bucket, deployment identities, APIs, and initial IAM.
- [ ] Create a dedicated state bucket with uniform bucket-level access, versioning, retention/recovery protection, audit logging, and no public access.
- [ ] Create separate state prefixes or buckets for each environment and document the isolation model.
- [ ] Create bootstrap, Terraform deployment, runtime, migration, backup, and operator identities separately.
- [ ] Use short-lived operator or federated credentials for bootstrap; do not create or commit service-account JSON keys.
- [ ] Configure Terraform's `gcs` backend and verify concurrent state access behavior.
- [ ] Test state recovery from an earlier object version in a disposable environment.
- [ ] Document the handoff from bootstrap identity to least-privilege routine CI identity.

## 4. Terraform repository foundation

- [ ] Add Terraform roots under `environments/dev` and `environments/prod`; add `staging` only if approved.
- [ ] Configure the official `hashicorp/google` provider and any explicitly required beta provider resources.
- [ ] Pin Terraform and provider versions and document the upgrade process.
- [ ] Add shared variables, naming, labels, project/region validation, and environment validation.
- [ ] Add modules only for repeated PF patterns such as Cloud Run service, Cloud Run Job, Scheduler job, service account, and Artifact Registry repository.
- [ ] Keep modules small and avoid abstractions that hide IAM, ingress, or cost behavior.
- [ ] Add `terraform fmt -check`, `terraform validate`, linting, and static policy checks.
- [ ] Add import documentation for existing resources and prevent accidental duplicate creation.
- [ ] Add documentation for plan files, state sensitivity, and no-secret handling.

## 5. Keyless CI/CD and approvals

- [ ] Configure GitHub Actions authentication with Workload Identity Federation or an equivalent keyless mechanism.
- [ ] Create a dedicated plan identity with read access and a separate apply identity with approved write permissions.
- [ ] Restrict production apply to merged pull requests and an explicit environment approval.
- [ ] Serialize applies per environment and prevent concurrent state mutation.
- [ ] Publish sanitized plan summaries without publishing Terraform state or secret values.
- [ ] Add post-apply verification and fail the workflow when protected policy checks fail.
- [ ] Define a break-glass process with separate authorization; never grant standing owner/editor access to CI.
- [ ] Document the cheapest viable CI/execution option and compare GitHub Actions with Infrastructure Manager.

## 6. GCP APIs and security policy

- [ ] Define an explicit allowlist of required APIs; do not enable arbitrary services through modules.
- [ ] Manage required APIs idempotently and document APIs that remain external prerequisites.
- [ ] Add a policy assertion that `containerscanning.googleapis.com` remains disabled.
- [ ] Preserve `containeranalysis.googleapis.com` unless a separate approved decision changes that requirement.
- [ ] Add a read-only validation job for forbidden APIs and unexpected API re-enablement.
- [ ] Verify the validation does not disable unrelated APIs automatically.
- [ ] Add IAM policy checks for public backend invokers, wildcard principals, owner/editor grants, and service-account impersonation.
- [ ] Add labels and billing metadata sufficient to identify PF-managed resources and cost ownership.

## 7. Artifact Registry and container delivery

- [ ] Represent approved Artifact Registry repositories and cleanup policies.
- [ ] Decide which existing repositories are imported and which are external/shared.
- [ ] Keep image build and application tests in service repositories; consume immutable image digests from deployment configuration.
- [ ] Document image promotion from dev to prod and approved rollback digests.
- [ ] Verify cleanup policies cannot delete active or approved rollback artifacts.
- [ ] Verify no vulnerability-scanning API is re-enabled by repository or image configuration.

## 8. Cloud Run and runtime resources

- [ ] Model `pf-svc-user`, `pf-svc-gateway-proxy`, `pf-svc-income`, and `pf-svc-reference` Cloud Run services.
- [ ] Model scale-to-zero, region, ingress, startup/liveness probes, concurrency, timeout, and resource limits explicitly.
- [ ] Keep proxy liveness public where approved and backend health reachable only by native private probes.
- [ ] Restrict backend Cloud Run invokers to the gateway proxy identity.
- [ ] Restrict gateway invocation to the approved API Gateway identity.
- [ ] Configure runtime service accounts with dedicated database/runtime permissions.
- [ ] Bind Secret Manager references without storing secret values in Terraform.
- [ ] Add deployment verification for revision health, traffic, identity, and image digest.
- [ ] Document Cloud Run rollback and traffic restoration without changing database ownership state implicitly.

## 9. Jobs, Scheduler, API Gateway, and IMP-022 rollout

- [ ] Model the `pf-svc-user` Cloud Run Job entrypoint and Cloud Scheduler trigger using separate identities.
- [ ] Grant the Job only the approved Identity Platform disable/revoke permissions and direct Neon access required by its contract.
- [ ] Prevent the Job or Scheduler from invoking the user service over an unapproved public path.
- [ ] Model API Gateway routing and service-level IAM while keeping user introspection application-internal.
- [ ] Define runtime configuration for `LEGACY_ONLY`, `INCOME_BLOCKED`, and `USER_ONLY` without activating a mode prematurely.
- [ ] Encode deployment dependencies so `pf-db` migrations precede consumers that require them.
- [ ] Add explicit rollout gates for canonical owner UID verification, allowlist provisioning, income backfill, observation, and final constraints.
- [ ] Document that Terraform apply success does not prove database migration, backfill, Postman, or authorization acceptance criteria.
- [ ] Test rollback before and after the `NOT NULL`/FK constraint phase according to IMP-022.

## 10. Validation and operations

- [ ] Validate dev infrastructure creation, update, import, and controlled destroy in a disposable project.
- [ ] Validate prod plans without applying them until approval gates are satisfied.
- [ ] Test IAM boundaries with positive and negative invocations between proxy and backends.
- [ ] Test private backend probes and public proxy liveness.
- [ ] Test state lock contention, state recovery, and failed apply recovery.
- [ ] Test forbidden API policy detection, especially Container Scanning re-enablement.
- [ ] Test missing secrets and invalid image digests fail before production traffic changes.
- [ ] Run security, cost, drift, and orphan-resource reviews.
- [ ] Publish sanitized evidence and update the coordination Issue.
- [ ] Document routine operations, emergency access, rollback, and repository decommissioning.

## Delivery order

1. Authorize the design, repository, owners, target project, and environment model.
2. Perform the read-only inventory and classify existing resources.
3. Bootstrap the state bucket and identities with a reviewed, idempotent procedure.
4. Create `pf-cloud-infra` roots, provider configuration, CI validation, and policy checks.
5. Import or create shared APIs, Artifact Registry, IAM, and Secret Manager references.
6. Deploy non-production Cloud Run, Job, Scheduler, and API Gateway resources.
7. Validate service identity boundaries, probes, rollback, state recovery, and cost behavior.
8. Coordinate production deployment with `pf-db`, `pf-svc-user`, `pf-svc-gateway-proxy`, and `pf-svc-income`.
9. Apply IMP-022 rollout gates in dependency order; never infer data ownership from infrastructure state.
10. Promote to production only after reviewed plans, explicit approval, and sanitized evidence.
