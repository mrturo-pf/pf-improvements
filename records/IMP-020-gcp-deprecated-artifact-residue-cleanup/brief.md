# Brief: GCP deprecated artifact and secret residue cleanup

Date: 2026-11-29  
Status: proposed  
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

Five Secret Manager resources are strong residue candidates because they are not
referenced by the active Cloud Run service templates:

```text
PF_INCOME_API_KEY
PF_RATES_GDRIVE_EXPORT_FOLDER_ID
PF_REFERENCE_API_KEY
PF_REFERENCE_DATABASE_URL
PF_REFERENCE_GDRIVE_EXPORT_FOLDER_ID
```

This is a candidate list, not deletion authorization. Secret access logs returned no
matching `AccessSecretVersion` events in the inspected 30-day window, but logging
coverage must be confirmed before treating that as proof of non-use.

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
