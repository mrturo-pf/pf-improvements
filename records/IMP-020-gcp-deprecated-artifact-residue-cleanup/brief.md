# Brief: GCP deprecated artifact and secret residue cleanup

Date: 2026-11-29  
Status: completed; lifecycle and consumer smoke-test follow-ups deferred
Level: L  
Scope: read-only inventory and safe retirement of GCP resources left behind by PF service renames.

## Objective

Determine whether the PF renames left active or unused GCP artifacts under the former
`pf-rates`, `pf-payroll`, or pre-normalization reference/income identities, then retire
only resources whose ownership and rollback impact are proven.

## Initial finding

A read-only inventory of project `coreassistant-474022` found no active Cloud Run service,
Artifact Registry repository, or service account named `pf-rates` or `pf-payroll`. The
active runtime uses `pf-svc-reference`, `pf-svc-income`, and `pf-svc-gateway-proxy`.

Five Secret Manager resources were initially identified as residue candidates because
they were not referenced by the active Cloud Run service templates:

```text
PF_INCOME_API_KEY
PF_RATES_GDRIVE_EXPORT_FOLDER_ID
PF_REFERENCE_API_KEY
PF_REFERENCE_DATABASE_URL
PF_REFERENCE_GDRIVE_EXPORT_FOLDER_ID
```

All seven Secret Manager candidates were quarantined, removed from active runtime
mappings where applicable, and deleted individually after IAM and health validation.
Secret access logs were not treated as conclusive because access-log coverage was
restricted by VPC Service Controls. Remaining work is operational lifecycle and consumer
smoke-test follow-up, not active Secret Manager residue.

## Non-objectives

- Do not delete active secrets, revisions, images, service accounts, or gateways in this
  preparation slice.
- Do not rewrite historical improvement evidence containing former names.
- Do not change service code, API routes, database schemas, or deployment workflows as
  part of the inventory.
- Do not remove independent `gcp-scheduler-runner` or `gcp-todoist-runner` resources
  without a separate ownership review.

## Acceptance criteria

1. Every candidate resource has an owner, consumer, IAM, access-log, and rollback
   classification.
2. Active Cloud Run templates and deployment workflows reference only approved current
   secret names.
3. No old-name Cloud Run service, Artifact Registry repository, service account, API
   Gateway, or active backend is missed by the inventory.
4. Any deletion or IAM change is separately approved, reversible where practical, and
   evidenced without recording secret values or production payloads.
5. Current operational documentation no longer instructs operators to recreate obsolete
   secret names.
