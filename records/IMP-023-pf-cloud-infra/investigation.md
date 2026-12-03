# Investigation: centralized GCP infrastructure with Terraform

Date: 2026-12-03  
Status: proposed design baseline  
Level: L

## Current state

The PF ecosystem has several independent service repositories and GCP resources, but no dedicated infrastructure repository that owns the complete cloud deployment model. Infrastructure decisions are distributed across service repositories, scripts, deployment documents, manual commands, and GCP configuration.

The intended repository boundary is:

```text
pf-db                    schema, migrations, seeds
pf-svc-user              user/workspace behavior and service code
pf-svc-income            income behavior and service code
pf-svc-reference         reference behavior and service code
pf-svc-gateway-proxy     gateway behavior and service code
pf-postman               API collection and environments
pf-cloud-infra           GCP resources, IAM, deployment wiring, and shared runtime configuration
```

No application repository should become the owner of another service's Cloud Run IAM or shared platform resources.

## Verified GCP observations

The active local GCP session identified project `coreassistant-474022`. At investigation time:

- `containerscanning.googleapis.com` was enabled and was explicitly disabled as an operational action.
- `containeranalysis.googleapis.com` remains enabled for general Container Analysis functionality.
- Artifact Registry contains Docker repositories including `pf-svc-income`, `pf-svc-reference`, `cloud-run-source-deploy`, `gcp-scheduler-runner`, and `gcp-todoist-runner`.
- A legacy Container Registry listing was not available for the project; the project currently uses Artifact Registry repositories for the listed workloads.

These observations are evidence for the initial design, not permission to infer that all production resources have been inventoried. A fresh read-only inventory is required before Terraform imports or manages existing resources.

## Problem

Manual or service-local infrastructure management creates several risks:

- configuration drift between environments;
- unclear ownership of IAM and service invocation boundaries;
- accidental re-enabling of disabled APIs;
- credentials stored in CI or local configuration;
- inability to review the full impact of a deployment;
- state loss or concurrent Terraform execution;
- unsafe coupling between infrastructure deployment and database/data migrations;
- unclear rollback behavior across Cloud Run, jobs, Scheduler, and database gates.

IMP-022 makes these risks more important. The multi-user rollout requires coordinated IAM, Cloud Run services, the user service, proxy routing, income transition modes, Cloud Run Job/Scheduler behavior, and production gates. Those controls need one infrastructure owner while remaining separate from service implementation.

## Candidate architecture

```text
GitHub: pf-cloud-infra
        |
        | pull request: fmt, validate, lint, policy checks, terraform plan
        v
keyless CI identity via Workload Identity Federation
        |
        v
Terraform + hashicorp/google provider
        |
        +--> GCS remote state (versioning, retention, restricted IAM)
        |
        +--> GCP project resources
              +--> APIs and Artifact Registry
              +--> Cloud Run services and Jobs
              +--> Cloud Scheduler
              +--> API Gateway and IAM
              +--> Secret Manager references
              +--> observability and runtime configuration
```

Production apply must be a separately approved action. CI must not use a long-lived service-account key committed to GitHub or stored as a repository secret when Workload Identity Federation is available.

## State and bootstrap

The GCS backend has a bootstrap dependency: the state bucket, versioning, retention, and Terraform deploy identity must exist before normal Terraform initialization. Bootstrap must therefore be a small, reviewed, idempotent process with one of these approved shapes:

1. a separately reviewed bootstrap stack applied once by an operator;
2. a dedicated bootstrap project/state that creates the workload project state bucket and identities;
3. Google Cloud Infrastructure Manager managing the bootstrap while the repository remains Terraform-compatible.

The bootstrap path must not use the project owner account for routine applies and must document the handoff to the least-privilege Terraform identity.

## IMP-022 integration constraints

Infrastructure must support, but not silently perform, the following sequence:

1. apply database schema migrations before consumers require them;
2. deploy `pf-svc-user` and its private introspection route;
3. restrict backend invocation to the proxy identity;
4. deploy the gateway proxy and API Gateway boundary;
5. verify the legacy owner UID, allowlist, and income backfill;
6. keep income in the approved transition mode until ownership evidence passes;
7. activate `USER_ONLY` only after the observation and validation gates;
8. apply final database constraints only after the ownership cutover;
9. retire legacy API keys only after the final gate.

Terraform may manage resources and configuration flags, but it must not claim that a data backfill, API contract validation, or database constraint validation occurred merely because an infrastructure apply succeeded.

## Required security controls

- Separate bootstrap, Terraform deployment, runtime, migration, backup, and operator identities.
- Use least-privilege IAM and explicit service-to-service invoker bindings.
- Keep the proxy as the only public backend routing facade where required by the ecosystem design.
- Keep backend health private and use native Cloud Run probes.
- Keep secrets in Secret Manager and expose only secret references/configuration metadata in Terraform.
- Treat the Terraform state as sensitive operational data; protect it with bucket IAM, versioning, retention, and audit logs.
- Represent the disabled Container Scanning API as a policy assertion or validation rule, not as a resource that can be accidentally re-enabled.
- Require review for changes to IAM, public ingress, API enablement, state backends, and production environments.

## Evidence requirements

Evidence must contain only sanitized metadata:

- repository commit and Terraform/provider versions;
- environment and project identifier where approved;
- plan/apply run identifier;
- resource names and change summary;
- policy validation results;
- IAM and state-protection checks;
- rollback or import test result.

Evidence must never contain state files, secret values, access tokens, authorization headers, private payloads, or raw CI logs with credentials.
