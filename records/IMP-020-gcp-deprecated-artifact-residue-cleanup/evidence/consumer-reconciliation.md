# IMP-020 consumer reconciliation evidence

Date: 2026-11-29  
Mode: read-only  
Project: `coreassistant-474022`

## Static references

A repository search across active module, script, Postman, and improvement paths found no
references to these candidate secret names in executable deployment/configuration paths:

```text
PF_INCOME_API_KEY
PF_RATES_GDRIVE_EXPORT_FOLDER_ID
PF_REFERENCE_API_KEY
PF_REFERENCE_DATABASE_URL
PF_REFERENCE_GDRIVE_EXPORT_FOLDER_ID
```

Historical improvement records and generated artifacts were not treated as live
consumers. No secret values were read.

## GCP metadata

All five candidate Secret Manager resources still exist. Their creation dates range from
2026-09-13 through 2026-11-22. They have no labels in the inspected metadata output.

The active Cloud Run service templates reference none of the five candidate names. The
active references are documented in the parent investigation.

## IAM findings

The candidate secrets retain a mixture of current deployer/runtime principals and deleted
legacy principals. In particular, several policies retain deleted service-account
identities associated with the former `pf-rates`/legacy service names. This is evidence of
permission residue, not proof that the secret value is unused.

The current service-account principals observed on candidate policies include service
accounts for the renamed reference/income services. Their presence requires an owner
review before removing access because it may represent an incomplete migration or a
rollback compatibility grant.

## Disposition

No mutation was performed. The following gates remain open:

- verify Secret Manager data-access audit-log coverage and retention;
- identify whether current principals are intentionally retained for rollback;
- compare secret versions and creation history without reading values into files;
- obtain per-secret owner approval;
- remove stale IAM bindings before considering secret deletion;
- validate gateway, reference, income, and export flows after any approved change.

## Reproducible read-only checks

The baseline was obtained with read-only operations equivalent to:

```bash
gcloud run services describe <service> --region <region>
gcloud secrets describe <secret>
gcloud secrets get-iam-policy <secret>
gcloud logging read 'protoPayload.serviceName="secretmanager.googleapis.com" AND protoPayload.methodName:"AccessSecretVersion"'
```

Commands must use the approved project explicitly and must never print or persist secret
values.
