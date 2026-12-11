# IMP-019 final Cloud Run revision cleanup — 2026-11-29

## Execution

The approved retention script completed successfully:

```text
./scripts/cleanup-imp019-old-cloud-run-revisions.sh --delete
```

It retained the six most recent revisions per service and deleted older revisions with no
traffic.

## Final revision counts

```text
pf-svc-reference:      6 revisions; traffic on pf-svc-reference-00018-w84
pf-svc-income:         6 revisions; traffic on pf-svc-income-00031-9h7
pf-svc-gateway-proxy:  6 revisions; traffic on pf-svc-gateway-proxy-00007-2cb
```

No active traffic revision was deleted. Image digests were not deleted by this operation.

## Post-cleanup validation

The first immediate probe experienced transient network timeouts. Three consecutive retry
rounds then returned:

```text
Gateway /reference/health → 200
Gateway /income/health    → 200
```

## Closure

Cloud Run revision retention is now bounded to the approved six-revision rollback set per
service. Artifact Registry lifecycle policies are enforced separately; active image
retention remains independent from revision deletion.
