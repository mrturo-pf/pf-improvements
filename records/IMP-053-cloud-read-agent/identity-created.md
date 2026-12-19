# IMP-053: GCP identity created (step 2)

Done 2026-12-18 by the main session at the owner's explicit order, with the owner's own `gcloud` credentials. No project, number or account identifier is recorded here.

## What was created

- One service account, no user-managed keys (only the system-managed key every account has).
- One project-level custom role with 27 read-only permissions: Cloud Run services, revisions, configurations, routes, locations, jobs and executions (get, list), `getIamPolicy` on services and jobs, Scheduler jobs and locations (get, list), project `get` and `getIamPolicy`, service-account `get`, `list` and `getIamPolicy`, service-account key `list`, and custom-role `get` and `list`.
- One unconditioned project binding of that role to the account.
- One log view on the `_Default` bucket, bound to the account with `roles/logging.viewAccessor` and an IAM condition limited to that view. The view filter is `resource.type="cloud_run_revision" AND resource.labels.service_name:"pf-" AND NOT LOG_ID("cloudaudit.googleapis.com/data_access")`.
- Two more log views on `_Default`, each with its own conditioned binding: one for Scheduler job logs (`resource.type="cloud_scheduler_job"`) and one for the `gcp-scheduler-runner` Cloud Run service. Verified: all three views are readable by the account; a non-PF Cloud Run service stays hidden.
- Token-creator on the account for the owner only.
- Before this, the project-level token-creator binding of a Firebase admin service account was removed (finding 1 of `iam-snapshot.md`).

## Checks (read back, as the account via impersonation)

- `testIamPermissions` on the project with 26 excluded permissions (secret and parameter access, act-as and token minting, key creation, invoke, job run, storage, private logs, BigQuery, every `setIamPolicy`, service update and create) plus two controls: only the two controls were granted. On a PF Cloud Run service: only `get` and `getIamPolicy`; invoke, update and `setIamPolicy` denied.
- Functional: Cloud Run services list works; PF service logs readable through the view; a non-PF Cloud Run service, Scheduler job logs, audit logs and Compute logs return nothing, while the owner sees the non-PF and Scheduler logs (positive control).
- Token minting needed about two minutes after the binding (IAM propagation).

## Limits found

- The view filter allows nesting depth 1, so it cannot OR several resource types or list service names. It uses a substring match on `pf-` (matches any Cloud Run service whose name contains `pf-`), and it excludes Scheduler job logs and `gcp-scheduler-runner` logs. The two extra views above cover them (owner decision 2026-12-18).
- The `cloudaudit.googleapis.com/data_access` exclusion is defensive: Admin Activity audit logs live in `_Required`, outside this view.
- The earlier count of 26 permissions was a miscount; the role has 27.

## Rollback

Remove the owner's token-creator binding and the two project bindings of the account, delete the log view, delete the custom role, then delete the service account. The pre-change policy copies are held by the owner outside the repository.
