# IMP-019 lifecycle policy proposal — 2026-11-29

## Scope

This is a proposal only. It does not change Artifact Registry or Cloud Run settings.

## Current baseline

Observed repository sizes:

```text
pf-svc-reference:      approximately 964 MB
pf-svc-income:         approximately 2.57 GB
cloud-run-source-deploy: approximately 683 MB
```

No cleanup policies were configured on the inspected repositories. The active gateway
package is `pf-svc-gateway-proxy`; retired `pf-gateway-proxy` and `pf-svc` packages have
already been deleted.

## Proposed retention model

For service-specific repositories:

- retain the current active digest;
- retain the latest five approved rollback digests;
- delete untagged digests older than 30 days after confirming they are not used by any
  Cloud Run revision;
- retain immutable release tags required by the rollback runbook.

For `cloud-run-source-deploy`:

- keep the active `pf-svc-gateway-proxy` digest;
- keep the latest five gateway rollback digests;
- do not apply a package-wide policy until package ownership is separated or each package
  has an explicit retention rule;
- review the active vulnerability-scanning setting and cost impact separately.

## Cloud Run revision retention

Keep the active revision plus the approved rollback set. Do not delete revisions merely
because they have no traffic; first verify the rollback window and release evidence.

## Required approval and validation

Before applying a cleanup policy:

1. compare all revision image digests with retained Artifact Registry versions;
2. export sanitized digest/retention evidence;
3. obtain owner approval for the retention window;
4. use dry-run mode where supported;
5. apply the policy during a monitored window;
6. validate Gateway health and the rollback target afterward.

A dry-run policy draft is stored in
`artifact-registry-cleanup-policy-dry-run.json`. It targets the service-specific repositories
only. No lifecycle policy was applied by IMP-019 because the installed gcloud 590 CLI does
not expose cleanup-policy flags; applying it would require a supported CLI/API workflow
from the approved perimeter.
