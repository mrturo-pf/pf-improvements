# Migration note

This repository centralizes the PF improvement artifacts previously distributed
across `pf-base` and module repositories. The source repositories retain their Git
history and implementation documentation; this repository is the new canonical
home for improvement investigations, briefs, recommendations, plans, and generated
coordination context.

The existing GitHub Issues and Project remain the operational coordination layer.
Canonical Issue and Project links are updated after the repository's first release.
Historical metadata that was not present in source documents is marked explicitly as
unrecorded rather than inferred.

## Improvement renumbering (2026-12-11)

`IMP-014` was never assigned, which left a gap in the sequence. Every improvement from
the former `IMP-015` onward moved down by one so that `IMP-001` through `IMP-033` are
contiguous. Directories, scripts, links, manifest entries, and references in every PF
repository use the current IDs.

Git history, merged pull request titles, branch names, and GitHub Issue titles created
before this change keep the previous IDs. Use this table to translate them.

| Previous ID | Current ID | Slug |
| --- | --- | --- |
| `IMP-015` | `IMP-014` | `backend-request-correlation-id` |
| `IMP-016` | `IMP-015` | `gcp-native-api-gateway` |
| `IMP-017` | `IMP-016` | `gateway-api-key-ownership` |
| `IMP-018` | `IMP-017` | `active-service-name-normalization` |
| `IMP-019` | `IMP-018` | `pf-common-and-gateway-service-renaming` |
| `IMP-020` | `IMP-019` | `gcp-deprecated-artifact-residue-cleanup` |
| `IMP-021` | `IMP-020` | `scheduled-cloud-run-lifecycle-audit` |
| `IMP-022` | `IMP-021` | `multi-user-workspaces` |
| `IMP-023` | `IMP-022` | `pf-cloud-infra` |
| `IMP-024` | `IMP-023` | `github-repository-governance` |
| `IMP-025` | `IMP-024` | `release-environment-promotion` |
| `IMP-026` | `IMP-025` | `cicd-supply-chain-security` |
| `IMP-027` | `IMP-026` | `service-catalog-ownership` |
| `IMP-028` | `IMP-027` | `policy-as-code` |
| `IMP-029` | `IMP-028` | `disaster-recovery-restore-drills` |
| `IMP-030` | `IMP-029` | `scheduler-workload-authentication` |
| `IMP-031` | `IMP-030` | `agents-readme-standard` |
| `IMP-032` | `IMP-031` | `user-correlation-and-membership-authorization` |
| `IMP-033` | `IMP-032` | `real-employment-data-removal` |
| `IMP-034` | `IMP-033` | `gcp-project-id-externalization` |
