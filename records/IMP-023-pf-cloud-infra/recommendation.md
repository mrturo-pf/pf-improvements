# Recommendation: centralized GCP infrastructure with Terraform

Date: 2026-12-03  
Status: proposed; authorization and implementation pending  
Level: L

## Recommendation

Create `pf-cloud-infra` as an independent repository for PF cloud infrastructure. Use Terraform with the official `hashicorp/google` provider, a remote GCS backend, and keyless CI authentication through Workload Identity Federation.

The repository should own declarative GCP resources and cross-service deployment wiring. It should not own application source, database migrations, service-domain authorization, API contracts, or data backfills.

## Repository boundary

`pf-cloud-infra` should manage:

- enabled APIs from an explicit allowlist;
- Artifact Registry repositories and cleanup policies;
- Cloud Run service/job deployment configuration;
- Cloud Scheduler jobs;
- API Gateway and ingress boundaries;
- service accounts and least-privilege IAM;
- Secret Manager references and runtime bindings;
- observability configuration;
- environment-specific runtime settings;
- state backend and infrastructure policy checks.

The owning service repositories continue to manage their application code, Dockerfiles, tests, migrations, API documentation, and domain behavior.

## Environment model

Use separate Terraform roots and state locations for at least:

```text
environments/dev
environments/prod
```

Add `staging` only when there is a real promotion requirement. Prefer separate GCP projects for environments. If the current project must host more than one environment temporarily, use strict state prefixes, labels, IAM, and naming boundaries and document the migration path.

Each environment must have:

- a separate remote state prefix or bucket;
- a separate deployment identity;
- separate Secret Manager bindings;
- environment-specific Cloud Run and Scheduler resources;
- explicit approval requirements.

## Terraform state

Use a dedicated GCS bucket with:

- uniform bucket-level access;
- object versioning;
- retention or recovery protection;
- restricted IAM;
- audit logging;
- separate prefixes per environment;
- no public access.

The bootstrap process must create the bucket and identities before normal Terraform runs. Bootstrap credentials must be short-lived or operator-controlled and must not become the routine CI identity.

## CI/CD

Pull requests should run:

```text
terraform fmt -check
terraform init
terraform validate
lint and policy checks
terraform plan
```

Production apply should require:

- a merged pull request;
- a reviewed plan artifact;
- explicit environment approval;
- a keyless deploy identity;
- serialized state access;
- post-apply health and policy verification.

Do not apply automatically to production on every application image change unless the deployment policy explicitly approves that behavior.

## API and vulnerability-scanning policy

Required APIs must be declared from an allowlist. Terraform must not enable arbitrary services through transitive modules.

The initial project evidence showed:

```text
containerscanning.googleapis.com      disabled
containeranalysis.googleapis.com     enabled
```

The desired policy is to keep Container Registry Vulnerability Scanning disabled while preserving general Container Analysis functionality. This should be enforced through a policy/validation check and periodic read-only audit. It must not be modeled in a way that re-enables the disabled API during a routine `terraform apply`.

## IMP-022 deployment policy

The infrastructure implementation must expose explicit configuration for the multi-user rollout, including:

- proxy-to-user private invocation;
- backend invocation restricted to the proxy identity;
- Cloud Run Job and Scheduler identities;
- income transition modes;
- API Gateway route separation;
- public proxy liveness and private backend probes;
- legacy compatibility controls.

Terraform must not independently switch income to `USER_ONLY`, retire API Keys, or apply final database constraints. Those actions require evidence from `pf-db`, `pf-svc-user`, `pf-svc-gateway-proxy`, `pf-svc-income`, and the rollout gates documented by IMP-022.

## Cost and alternatives

The cheapest viable approach is Terraform with scale-to-zero Cloud Run resources, on-demand Jobs, Cloud Scheduler, Artifact Registry cleanup policies, and no always-on management service.

Google Cloud Infrastructure Manager is an acceptable execution alternative because it runs Terraform as a managed GCP service. It does not change the repository boundary or state/security requirements. Config Connector is not recommended initially because adopting Kubernetes solely for infrastructure management would add unnecessary operational complexity.

## Rollback

Rollback must be resource-specific and documented:

- revert Terraform configuration and apply an approved prior plan for infrastructure changes;
- restore the previous Cloud Run revision/image where safe;
- stop Scheduler/Job execution before correcting a broken automation path;
- do not use Terraform rollback as a substitute for database rollback or income data repair;
- preserve state versions and plan evidence;
- prohibit destructive `terraform destroy` in production except through a separately authorized break-glass procedure.
