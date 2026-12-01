# Investigation: GCP deprecated artifact and secret residue cleanup

Date: 2026-11-29  
Status: read-only baseline  
Level: L  
Project: `coreassistant-474022`

## Method and evidence boundary

The inventory used authenticated, read-only `gcloud` commands against Cloud Run,
Artifact Registry, Secret Manager, IAM service accounts, API Gateway, Cloud SQL, and
Cloud Logging. Resource names, URLs, image digests, secret values, credentials, and raw
production payloads were not copied into this record.

The evidence is a point-in-time baseline. A resource not observed in this query is not
proof that no external consumer exists.

## Active runtime inventory

| Surface | Observed active resources |
|---|---|
| Cloud Run | `pf-svc-reference`, `pf-svc-income`, `pf-svc-gateway-proxy`, `gcp-scheduler-runner`, `gcp-todoist-runner` |
| API Gateway | API/gateway `pf-svc`; one active API configuration observed |
| Artifact Registry | `pf-svc-reference`, `pf-svc-income`, `cloud-run-source-deploy`, `gcp-scheduler-runner`, `gcp-todoist-runner` |
| Cloud Run jobs | None observed |
| Cloud SQL | No instance returned by the inventory command |

No active resource with the names `pf-rates` or `pf-payroll` was observed in these
surfaces.

## Active Cloud Run secret references

The active service templates reference:

| Service | Current references |
|---|---|
| `pf-svc-reference` | `PF_SVC_REFERENCE_DATABASE_URL`, `PF_SVC_API_KEY`, `PF_SVC_REFERENCE_GDRIVE_EXPORT_FOLDER_ID` |
| `pf-svc-income` | `PF_SVC_INCOME_DATABASE_URL`, `PF_SVC_INCOME_API_KEY`, `PF_SVC_REFERENCE_API_KEY` |
| `pf-svc-gateway-proxy` | No Secret Manager reference observed |

The following Secret Manager resources were listed but were not present in those active
templates:

```text
PF_INCOME_API_KEY
PF_RATES_GDRIVE_EXPORT_FOLDER_ID
PF_REFERENCE_API_KEY
PF_REFERENCE_DATABASE_URL
PF_REFERENCE_GDRIVE_EXPORT_FOLDER_ID
```

The following similarly named resources are active and must not be treated as residue:

```text
PF_SVC_INCOME_DATABASE_URL
PF_SVC_API_KEY
PF_SVC_INCOME_API_KEY
PF_SVC_REFERENCE_API_KEY
PF_SVC_REFERENCE_DATABASE_URL
PF_SVC_REFERENCE_GDRIVE_EXPORT_FOLDER_ID
```

## Identity and image findings

The service-account inventory contains current `pf-svc-*` runtime/deployer/builder
identities and no `pf-rates` or `pf-payroll` identity. The live revisions use images from
current `pf-svc-*` repositories or the current gateway source-deploy repository. No old
`pf-rates` or `pf-payroll` Artifact Registry repository was observed.

Historical Cloud Run revisions remain for the current services. Their existence is
normal rollback material and must be classified by age, traffic, and approved rollback
window rather than deleted solely because they are not latest.

## Secret access-log limitation

A query for Secret Manager `AccessSecretVersion` activity in the inspected 30-day window
returned no rows. This is useful negative evidence but is not conclusive because the
availability and retention of data-access audit logs must be verified. Before cleanup,
check audit-log configuration, IAM bindings, deployment history, local scripts, external
jobs, and any approved rollback procedure.

## Classification

| Candidate | Current template reference | Preliminary classification | Required next step |
|---|---:|---|---|
| `PF_INCOME_API_KEY` | No | probable legacy income name | prove no external/rollback consumer |
| `PF_RATES_GDRIVE_EXPORT_FOLDER_ID` | No | probable pre-rename reference export name | prove no external/rollback consumer |
| `PF_REFERENCE_API_KEY` | No | probable pre-rename reference API name | compare with current caller contract |
| `PF_REFERENCE_DATABASE_URL` | No | probable pre-rename reference database name | confirm migrations and rollback history |
| `PF_REFERENCE_GDRIVE_EXPORT_FOLDER_ID` | No | probable pre-rename reference export name | confirm Sheets/export integration |

## Conclusion

The rename cleanup appears complete for active compute, registry, gateway, and IAM
identities. The remaining actionable residue is Secret Manager reconciliation plus a
separate documentation/workflow review. No deletion is justified by this investigation
alone.
