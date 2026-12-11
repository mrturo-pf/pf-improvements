# IMP-019 Artifact Registry dry-run policy applied — 2026-11-29

## Decision

The approved lifecycle proposal was applied in dry-run mode to the two service-specific
repositories only:

```text
pf-svc-reference
pf-svc-income
```

The shared `cloud-run-source-deploy` repository was intentionally excluded because it
contains multiple package identities and requires a separate ownership/retention decision.

## Policy

```json
{
  "cleanupPolicyDryRun": true,
  "cleanupPolicies": {
    "delete-untagged-after-30d": {
      "action": "DELETE",
      "condition": {
        "tagState": "UNTAGGED",
        "olderThan": "2592000s"
      }
    },
    "keep-six-most-recent": {
      "action": "KEEP",
      "mostRecentVersions": {
        "keepCount": 6
      }
    }
  }
}
```

The Artifact Registry REST API accepted the configuration for both repositories and
returned `cleanupPolicyDryRun: true`. No image deletion was requested or performed.

## Next decision

Observe the dry-run result during the agreed window. Before switching dry-run off:

1. compare candidate deletions with active and approved rollback revision digests;
2. verify no release tag required by rollback is selected for deletion;
3. confirm the six-version retention window remains adequate;
4. explicitly approve conversion from dry-run to enforcement.

No policy was applied to `cloud-run-source-deploy`, and no Cloud Run revisions were
deleted.
