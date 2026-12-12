# Plan: proxy scanned-image deploy

Date: 2026-12-12

Status: not started; provisional until the recommendation is approved

Level: L

Effort estimate: 1 to 2 days plus one operator step (reliability low: IAM and registry state not verified).

## Dependencies

- Hard: `IMP-036` first cut before this item (it likely changes the deployer's roles in the same `deploy.yml`). Order in the proxy repository: `IMP-042`, `IMP-029` implementation, `IMP-036`, this item.
- Hard: `IMP-025` first slice (pins the actions and composites used here).

## Slices

- [ ] Verify the live state: deployer and builder roles, an existing Artifact Registry repository, and the `GCP` environment branch rules.
- [ ] Add the `main` branch guard to the deploy job and the deployment-branches rule to the environment.
- [ ] Operator step: create the Artifact Registry repository with a cleanup policy and grant repository-level writer to the deployer.
- [ ] Split build and scan from deploy: build once, scan the exported image with the blocking gate, push to the registry, deploy by digest.
- [ ] Add the PR job that proves the gate fails on a vulnerable image; remove the guard that cannot fail and the duplicated `ruff` and `pytest` (with `IMP-047`).
- [ ] Complete one production merge with verification and a recorded rollback; retire the builder account after the window; publish sanitized evidence and update the coordination Issue.
