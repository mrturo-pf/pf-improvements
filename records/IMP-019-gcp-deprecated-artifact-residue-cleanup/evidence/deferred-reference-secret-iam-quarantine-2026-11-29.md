# IMP-019 deferred reference-secret IAM quarantine — 2026-11-29

## Scope

The active `pf-svc-reference` template uses the current names:

```text
PF_SVC_REFERENCE_DATABASE_URL
PF_SVC_REFERENCE_GDRIVE_EXPORT_FOLDER_ID
```

A repository search found no active references to these legacy resources:

```text
PF_RATES_GDRIVE_EXPORT_FOLDER_ID
PF_REFERENCE_DATABASE_URL
PF_REFERENCE_GDRIVE_EXPORT_FOLDER_ID
```

## Action completed

All IAM members were removed from the three legacy Secret Manager resources, including
current runtime/deployer principals and deleted former `pf-rates` principals. The
metadata-only policy verification returned zero remaining members for each resource.

The resources and their versions were retained. No values were read or changed.

## Deferred decision

These resources are not API-key secrets and may have external or rollback consumers
outside the repository. Their deletion remains deferred until the owner confirms:

- the Drive export destination is represented by the current `PF_SVC_REFERENCE_*` name;
- the current database secret is the approved rollback source;
- no external scheduled job or recovery procedure depends on the legacy names.

## Next step

After that confirmation, run a separate per-resource deletion check from the approved
perimeter and validate reference health plus the export/integration path after each
individual deletion.
