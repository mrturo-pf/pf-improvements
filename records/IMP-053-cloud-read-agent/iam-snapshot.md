# IMP-053: sanitized IAM snapshot (step 2)

Taken 2026-12-18, read-only, with the owner's own `gcloud` credentials. Project policy only: role, member types and counts, no project, number or account identifier. The raw policy was not stored in the repository.

| Role | Members (type count) | Condition |
| --- | --- | --- |
| `projects/<project>/roles/pfIdentityOutboxRuntime` | serviceAccount 1 |  |
| `roles/apigateway.serviceAgent` | serviceAccount 1 |  |
| `roles/apigateway_management.serviceAgent` | serviceAccount 1 |  |
| `roles/artifactregistry.reader` | deleted 1, serviceAccount 4 |  |
| `roles/artifactregistry.serviceAgent` | serviceAccount 1 |  |
| `roles/artifactregistry.writer` | deleted 1, serviceAccount 8 |  |
| `roles/bigquery.jobUser` | serviceAccount 1 |  |
| `roles/cloudaicompanion.serviceAgent` | serviceAccount 1 |  |
| `roles/cloudbuild.builds.builder` | serviceAccount 1 |  |
| `roles/cloudbuild.builds.editor` | deleted 1, serviceAccount 1 |  |
| `roles/cloudbuild.serviceAgent` | serviceAccount 1 |  |
| `roles/cloudfunctions.standardServiceAgent` | serviceAccount 1 |  |
| `roles/cloudscheduler.admin` | serviceAccount 1 |  |
| `roles/cloudscheduler.serviceAgent` | serviceAccount 1 |  |
| `roles/cloudsql.client` | deleted 1 |  |
| `roles/compute.instanceGroupManagerServiceAgent` | serviceAccount 1 |  |
| `roles/compute.serviceAgent` | serviceAccount 1 |  |
| `roles/containeranalysis.ServiceAgent` | serviceAccount 1 |  |
| `roles/containeranalysis.occurrences.viewer` | serviceAccount 1 |  |
| `roles/containerregistry.ServiceAgent` | serviceAccount 1 |  |
| `roles/containerscanning.ServiceAgent` | serviceAccount 1 |  |
| `roles/editor` | serviceAccount 2 |  |
| `roles/firebase.managementServiceAgent` | serviceAccount 1 |  |
| `roles/firebase.sdkAdminServiceAgent` | serviceAccount 1 |  |
| `roles/iam.serviceAccountTokenCreator` | serviceAccount 1 |  |
| `roles/iam.serviceAccountUser` | serviceAccount 3 |  |
| `roles/owner` | user 1 |  |
| `roles/parametermanager.parameterViewer` | serviceAccount 1 | yes |
| `roles/pubsub.serviceAgent` | serviceAccount 1 |  |
| `roles/run.admin` | deleted 1, serviceAccount 5 |  |
| `roles/run.builder` | deleted 1, serviceAccount 4 |  |
| `roles/run.developer` | deleted 2, serviceAccount 1 |  |
| `roles/run.serviceAgent` | serviceAccount 1 |  |
| `roles/run.viewer` | serviceAccount 1 |  |
| `roles/secretmanager.admin` | serviceAccount 1 |  |
| `roles/secretmanager.secretAccessor` | deleted 2 |  |
| `roles/serviceusage.serviceUsageConsumer` | deleted 2, serviceAccount 5 |  |
| `roles/storage.viewer` | deleted 1, serviceAccount 1 |  |
| `roles/vpcaccess.serviceAgent` | serviceAccount 1 |  |

## Checks for the new identity

- No agent service account exists yet; no project-level basic Viewer binding exists.
- Cloud Run invoke holders on the PF services are the gateway and proxy identities, `pf-svc-income` toward `pf-svc-reference`, and the income and user deployers. The new identity is not among them and must not be added.
- Secret Manager access in the policy: two deleted `secretAccessor` members only.

## Findings to resolve before creating the identity

1. One Firebase admin service account holds `roles/iam.serviceAccountTokenCreator` at project level, so it can mint tokens for any service account in the project, including the new one. Remove or narrow it first, or the "token-creator held only by the owner" exit criterion fails.
2. One deployer holds `roles/secretmanager.admin` and the deployers hold `roles/run.admin` at project level (broad; follow-up, not this step).
3. Two `roles/editor` service accounts (default compute and the project's own) and several `deleted:` members left in the policy.
4. One non-PF Cloud Run service grants `run.invoker` to `allUsers`.
