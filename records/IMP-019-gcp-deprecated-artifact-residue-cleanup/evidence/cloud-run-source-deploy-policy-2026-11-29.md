# IMP-019 shared source-deploy lifecycle enforcement — 2026-11-29

## Scope review

`cloud-run-source-deploy` now contains only the active package:

```text
pf-svc-gateway-proxy
```

The retired `pf-gateway-proxy` and provisional `pf-svc` packages were deleted earlier.
The active gateway has 100% traffic on `pf-svc-gateway-proxy-00007-2cb`.

A pre-enforcement review found no untagged gateway image older than 30 days.

## Policy applied

The same approved policy was enabled for the shared source-deploy repository:

```text
DELETE untagged versions older than 30 days
KEEP the six most recent versions per package
cleanupPolicyDryRun: false
```

The Artifact Registry API confirmed both policy IDs. No active gateway digest was
removed by this change.

## Remaining Cloud Run revision scope

Current services retain historical revisions:

```text
pf-svc-reference: 18 revisions
pf-svc-income: 31 revisions
pf-svc-gateway-proxy: 7 revisions
```

Revision deletion remains deferred until the rollback retention window is explicitly
approved. No Cloud Run revision was deleted.
