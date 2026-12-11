# IMP-019 final retired gateway package cleanup — 2026-11-29

## Execution

The approved cleanup script completed successfully:

```text
./scripts/cleanup-imp019-retired-gateway-images.sh --delete
```

Preconditions passed:

- active gateway package: `pf-svc-gateway-proxy`;
- no active Cloud Run service referenced either retired package;
- current service inventory was readable;
- deletion confirmation was explicitly supplied.

## Deleted packages

Artifact Registry package deletion operations completed and each package was verified
absent:

```text
cloud-run-source-deploy/pf-gateway-proxy
cloud-run-source-deploy/pf-svc
```

The active package was retained:

```text
cloud-run-source-deploy/pf-svc-gateway-proxy
```

No active Cloud Run service or traffic was changed.

## Remaining lifecycle scope

Artifact Registry cleanup policies, untagged image retention, vulnerability scanning
policy for `cloud-run-source-deploy`, and historical Cloud Run revision retention remain
operational follow-ups. They require a separate cost/rollback decision and were not
changed by this cleanup.
