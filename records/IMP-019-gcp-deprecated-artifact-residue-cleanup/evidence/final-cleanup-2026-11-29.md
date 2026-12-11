# IMP-019 final legacy secret cleanup — 2026-11-29

## Execution

The approved cleanup script completed successfully from an authorized environment:

```text
./scripts/cleanup-imp019-legacy-api-key-secrets.sh --delete
```

Preconditions passed:

- project: `coreassistant-474022`;
- active revision: `pf-svc-income-00031-9h7`;
- canonical `PF_SVC_API_KEY` reference present;
- legacy API-key references absent from the active template;
- IAM policy checks passed for all four candidates;
- no secret values were read;
- Gateway health passed before deletion.

## Deleted resources

The following Secret Manager resources were deleted individually and verified absent:

```text
PF_INCOME_API_KEY
PF_REFERENCE_API_KEY
PF_SVC_INCOME_API_KEY
PF_SVC_REFERENCE_API_KEY
```

No versions or values were exported. `PF_SVC_API_KEY` was retained.

## Post-delete validation

```text
Gateway /reference/health → 200
Gateway /income/health    → 200
```

The active Cloud Run revision and public gateway remained healthy after cleanup.

## Closure boundary

IMP-019's GCP artifact and legacy API-key secret cleanup is complete. Historical names
remain only in historical records or evidence where required for traceability. Any future
Sheets/Postman consumer validation belongs to the normal integration smoke-test cadence;
no secret values are stored in this record.
