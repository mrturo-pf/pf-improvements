# Brief: GCP auth without a silent fallback

Date: 2026-12-18

Status: proposed; registered after the intake review of 2026-12-18 (product review, then technical review)

Level: L (the technical review raised it from M: it changes a security control and touches four consumer repositories)

Type: security

Scope: The shared `gcp-auth` composite action in `pf-svc-common` must fail with a clear error when the Workload Identity exchange fails, and must never fall back to a long-lived service-account key.

## Objective

Every deploy authenticates only through Workload Identity, so a broken exchange is seen at once and no standing key is reachable from any pipeline.

## Non-objectives

- Pinning the `pf-svc-common` checkout and the `@main` docs workflows (`IMP-025` first slice, a prerequisite for the rollout order below).
- Changing Workload Identity roles, conditions or per-service deployers.
- Lockfiles and image digests (`IMP-050`).

## Affected repositories

`pf-svc-common` (owner), `pf-ops-billing`, `pf-svc-user`, `pf-svc-reference`, `pf-svc-income` (pin bumps and deployment docs). Owner operator steps outside the repositories: GitHub secrets and GCP keys.

## Current behavior

- **Verified in the code (2026-12-18):** `gcp-auth/action.yml` runs the Workload Identity step with `continue-on-error: true`, then runs a JSON-key step when that step fails (`credentials_json`). `deploy-reusable.yml` passes `secrets.GCP_SA_KEY` to the deploy job and to the smoke-test job; the secret is declared optional. `pf-svc-gateway-proxy` uses Workload Identity directly, with no fallback.
- **Verified live, read-only (2026-12-18):** no `GCP_SA_KEY` secret at repository level in the five service repositories, and none in their `GCP` environments; the organization level holds none either (checked after the owner granted the `admin:org` scope). In the last successful `main` deploy of `pf-svc-income`, `pf-svc-reference`, `pf-svc-user` and `pf-ops-billing`, the JSON-key step did not run. One legacy deployer service account holds two enabled user-managed keys created on 2026-10-15; its last use is not known yet. On 2026-12-18 the owner ordered both keys disabled (not deleted).
- **Contradiction to correct:** `IMP-005` records the key path as removed and the keys revoked; commits `961e73c` (2026-10-20) and `307e188` (2026-11-29) in `pf-svc-common` re-added the fallback and used the key as a bootstrap identity.

## Acceptance criteria

1. The action has no key path and a contract test in `pf-svc-common` proves it; a deploy with Workload Identity deliberately broken fails at the auth step with a clear error.
2. Each consumer deploys and passes its smoke test on Workload Identity after its pin bump, one consumer at a time, with a recorded revert-the-pin rollback.
3. A sanitized inventory of the GitHub secrets (repository, environment and organization level) and of the user-managed keys is recorded before and after.
4. The keys are disabled first, then deleted after the rollback window (owner step); a later deploy still succeeds.
5. The `IMP-005` record gets a dated correction note.
6. Deployment docs and workflow comments that describe the key as a current input are updated.

## Constraints

- Deleting a key or a secret is irreversible: disable first. Never restore an untracked key.
- Not in parallel with `IMP-047` or `IMP-050` (same repository).
- Cost impact: none (existing Workload Identity setup); cheaper alternatives: not applicable.

## Dependencies

- Blocked by: `IMP-025` first slice (so each consumer can take the change through its own pin).
- Blocks: none.
