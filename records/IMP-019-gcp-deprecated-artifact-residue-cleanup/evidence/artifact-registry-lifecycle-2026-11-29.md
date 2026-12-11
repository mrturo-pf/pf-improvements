# IMP-019 Artifact Registry and revision lifecycle review — 2026-11-29

## Artifact Registry findings

The active PF gateway image is stored under:

```text
cloud-run-source-deploy/pf-svc-gateway-proxy
```

The same repository also contains packages that correspond to retired/provisional gateway
identities:

```text
cloud-run-source-deploy/pf-gateway-proxy
cloud-run-source-deploy/pf-svc
```

No active Cloud Run service observed in the current inventory uses either retired package.
The active reference and income services use their own repositories:

```text
pf-svc-reference
pf-svc-income
```

The `pf-svc-reference` and `pf-svc-income` repositories have vulnerability scanning
disabled as required by the cost guard. `cloud-run-source-deploy` reports scanning active;
changing that setting is deferred because the repository contains multiple gateway package
identities and requires an owner/cost decision.

No cleanup policies were returned for the inspected repositories. The repositories are
large enough that unbounded image retention should be addressed, but deletion must be
based on active revision digests and the approved rollback window.

## Cloud Run revision findings

Current services retain multiple healthy historical revisions:

- `pf-svc-reference`: revisions through `00018`;
- `pf-svc-income`: revisions through `00031`;
- `pf-svc-gateway-proxy`: revisions through `00007`.

The latest revisions are active and healthy. Historical revisions were not deleted because
Cloud Run rollback retention is an operational decision separate from Secret Manager
cleanup.

## Recommendation

Create a separate infrastructure-lifecycle change to:

1. verify every digest used by active and approved rollback revisions;
2. classify `pf-gateway-proxy` and `pf-svc` package digests as historical or deletable;
3. define Artifact Registry cleanup policies that retain the current image and an approved
   rollback set;
4. define Cloud Run revision retention after the rollback window;
5. estimate the cost impact before changing scanning or retention settings.

No Artifact Registry image, package, repository, or Cloud Run revision was deleted in this
review.
