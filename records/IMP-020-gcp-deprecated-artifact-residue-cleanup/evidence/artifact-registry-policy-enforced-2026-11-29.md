# IMP-020 Artifact Registry lifecycle enforcement — 2026-11-29

## Enforcement

After reviewing the dry-run inventory, the approved policy was switched to enforcement
for the two service-specific repositories:

```text
pf-svc-reference
pf-svc-income
```

The active gateway/source-deploy repository was not changed.

## Effective policy

```text
DELETE untagged versions older than 30 days
KEEP the six most recent versions per package
```

The Artifact Registry API confirmed both policy IDs on both repositories. The API omits
`cleanupPolicyDryRun` when it is false, which confirms enforcement mode rather than dry-run
mode.

Before enforcement, the review found no old untagged candidates in `pf-svc-reference` and
two old untagged income digests beyond the 30-day threshold. The active income digest and
recent rollback set are within the keep window.

## Scope protection

No policy was applied to `cloud-run-source-deploy` because it contains multiple package
identities and requires a separate ownership/retention decision. No Cloud Run revisions
were deleted.

## Validation

Active service image digests were compared before enforcement. The current reference,
income, and gateway revisions remained unchanged. Health validation remains the normal
post-cleanup check through the public Gateway.
