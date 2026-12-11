# IMP-019 Cloud Run revision retention review — 2026-11-29

## Current traffic

Each active service has 100% traffic on its latest approved revision:

```text
pf-svc-reference      → pf-svc-reference-00018-w84
pf-svc-income         → pf-svc-income-00031-9h7
pf-svc-gateway-proxy  → pf-svc-gateway-proxy-00007-2cb
```

## Retention proposal

Retain the latest six revisions per service, including the active revision and five
rollback candidates:

```text
pf-svc-reference      → 00013 through 00018
pf-svc-income         → 00026 through 00031
pf-svc-gateway-proxy  → 00002 through 00007
```

Older revisions are candidates only. They must not be deleted until the owner confirms
that the rollback window for the corresponding service has closed and that the retained
set is sufficient.

## Safety notes

- No Cloud Run revision was deleted.
- The failed income revision `pf-svc-income-00030-zdc` remains in the retained set for
  traceability and rollback analysis.
- Revision deletion is independent of Artifact Registry cleanup; deleting a revision does
  not necessarily delete its image digest.
- A separate approved command must delete revisions one service at a time and validate
  Gateway health after each service.
