# IMP-020 final reference/Drive secret cleanup — 2026-11-29

## Execution

The approved deferred-reference cleanup script completed successfully:

```text
./scripts/cleanup-imp020-deferred-reference-secrets.sh --delete
```

Preconditions passed:

- active revision: `pf-svc-reference-00018-w84`;
- Gateway `/reference/health`: `200`;
- Gateway `/income/health`: `200`;
- IAM policy member count: zero for each candidate;
- no secret values read;
- current replacement secret references present in the active template.

## Deleted resources

The following legacy Secret Manager resources were deleted individually and verified
absent:

```text
PF_RATES_GDRIVE_EXPORT_FOLDER_ID
PF_REFERENCE_DATABASE_URL
PF_REFERENCE_GDRIVE_EXPORT_FOLDER_ID
```

The active replacement resources remain in use:

```text
PF_SVC_REFERENCE_DATABASE_URL
PF_SVC_REFERENCE_GDRIVE_EXPORT_FOLDER_ID
```

## Post-delete validation

```text
Gateway /reference/health → 200
Gateway /income/health    → 200
```

No service template or active traffic changed unexpectedly.

## Remaining scope

Secret Manager cleanup for the seven rename-related candidates is complete. Sheets/Postman
consumer smoke tests, Secret Manager data-access log review, Artifact Registry lifecycle
policy review, and old Cloud Run revision review remain operational follow-ups; they are
not unresolved Secret Manager resources in this record.
