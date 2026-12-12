# Brief: proxy scanned-image deploy

Date: 2026-12-12

Status: proposed; registered after the intake review of 2026-12-12 (`pf-product-owner`, `pf-tech-lead`, and `pf-thinker`)

Level: L

Type: security

Scope: Make the gateway proxy deploy only the exact image that passed a blocking vulnerability scan, and stop a manual dispatch from deploying an unreviewed branch.

## Objective

No `pf-svc-gateway-proxy` revision receives traffic unless the exact artifact deployed passed a blocking vulnerability scan, and the deploy job runs only from `main`.

## Non-objectives

- Migrating the proxy to `deploy-reusable.yml` (it would change the shared contract for three services).
- Build once and promotion between environments (`IMP-024`); the design here is compatible with it.
- The proxy's IAM grants on `pf-svc-reference`, `pf-svc-income`, and `pf-svc-user` (`IMP-036`), except where the new deploy flow needs a role change.
- Separating PR validation from post-merge pipelines in general (`IMP-047`); the duplicated `ruff` and `pytest` in the proxy `deploy.yml` are removed there.
- Paid vulnerability scanning in Artifact Registry.

## Affected repositories

`pf-svc-gateway-proxy`. Reuses the `docker-build-export` and `trivy-sarif-scan` composite actions of `pf-svc-common`, pinned by SHA. A GCP operator step (Artifact Registry repository and IAM) is required.

## Current behavior

- **Verified in the code (read-only review, 2026-12-12):** `pf-svc-gateway-proxy/.github/workflows/deploy.yml:62-82` deploys with `gcloud run deploy --source=.`, so Cloud Build compiles an image that nobody scans. The blocking Trivy scan in `ci.yml:44-54` scans a different image (`pf-svc-gateway-proxy:ci`). The `Dockerfile:13-15` runs `pip install .` without `uv.lock`.
- `deploy.yml:4-6` and `:43-46` have no branch guard for `workflow_dispatch`, unlike the services (`deploy-reusable.yml:387`).
- `deploy.yml:57-60` checks values that are hard-coded in the same file, so the guard cannot fail.
- **Not verified (needs live evidence):** the roles of `pf-svc-gateway-proxy-deployer` and `-builder`, whether an Artifact Registry repository for the proxy exists, and the branch rules of the GitHub environment `GCP`.

## Recommended design direction (to be confirmed in the recommendation)

Build and scan in GitHub inside the proxy repository, push the scanned image to an Artifact Registry repository of the proxy, and deploy by digest, with the composites above pinned by SHA. The deployer no longer needs Cloud Build or the source bucket, so the builder service account can be retired after the rollback window (a net IAM reduction, aligned with `IMP-036`). Two alternatives were rejected: migrating to the shared workflow, and deploying with `--no-traffic` while scanning in Artifact Registry (paid scanning).

## Constraints

- Cheapest viable architecture: about $0 only if the images fit the shared Artifact Registry free tier with a cleanup policy; that total is not verified and must be shown.
- Traffic rollback: `gcloud run services update-traffic` to the previous revision. Workflow rollback: revert to `--source` while the builder account is kept during the window.
- This pipeline path runs only on push, so its first run is a production merge: name the operator and prepare the revert.
- The proxy is on the request path of all traffic.

## Acceptance criteria

1. The deploy job runs only from `main` (`if: github.ref == 'refs/heads/main'`), and the `GCP` environment restricts deployment branches to `main`.
2. The deploy job `needs` the build and scan job and deploys the digest of the scanned image; a run shows it.
3. A PR job exercises the scan gate against an old public image pinned by digest with fixable critical or high findings, and the gate is shown failing without touching production.
4. The guard that cannot fail is removed or made meaningful.
5. One production merge completes with revision Ready, traffic, and the identity-token health check passing; the rollback is recorded.
6. The Artifact Registry total with its cleanup policy is shown to fit the free tier, and the builder account is retired after the rollback window.
7. The proxy `AGENTS.md` and CI docs describe what runs on PR and after merge.

Discovered in: the portfolio review of GitHub Actions workflows, 2026-12-12 (`IMP-047` intake).
