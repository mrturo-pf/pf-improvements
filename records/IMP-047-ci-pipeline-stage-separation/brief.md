# Brief: CI pipeline stage separation

Date: 2026-12-12

Status: proposed; registered after the intake review of 2026-12-12 (product review and technical review, with design); owner decisions recorded below

Level: L

Type: tooling

Scope: Make every GitHub Actions workflow follow two rules: pull request checks do the validation, and pipelines that run after merge only deploy, migrate, or publish and verify that action against the live target. No safety gate between a commit and production may be lost.

## Objective

1. PR checks are where validation happens.
2. Post-merge (push to `main`) pipelines only deploy, migrate, or publish, and verify that action against the live target.

## The boundary (acceptance rule)

A post-merge step is legitimate only if at least one of these holds:

- **A.** It acts on production state: deploy, migrate, seed, publish, push an image or release, set traffic, grant runtime IAM.
- **B.** It verifies the result of an A step against the live target: revision Ready and traffic, `/health` and smoke on the deployed service, `migration-check` and the identity or ownership check against the production database, post-publish checks.
- **C.** It depends on live state or production secrets that a PR run cannot or must not reach, and it blocks the A step it precedes: the Artifact Registry scanning guard, secret-presence checks, environment approval.
- **D.** It inspects the exact artifact being deployed when that artifact did not exist at PR time (a scan of an image rebuilt after merge). This counts only while the pipeline rebuilds; it disappears with a build-once design (`IMP-024`).

Anything else is repeated validation and is removed: a step that re-runs a command a required PR check already ran, with the same inputs, and no dependency on live state. A guard that cannot fail, or runs with `continue-on-error`, must be made blocking or be removed. Failure and success notifications are allowed.

**Non-weakening rule.** No change may reduce the set of blocking checks between a commit and production. Equivalence is defined on inputs, not only on the tree: the same tree (branch protection is strict), dependencies installed from `uv.lock` in frozen mode, and `pf-svc-common` checked out at the caller's SHA. Every removed step maps to a named required PR check that proves the same thing with those inputs. A PR check that deploy safety depends on must be a required check. If no such check exists, the step stays.

## Non-objectives

- The `build` job on push stays: it produces the image that is deployed, and its schema-contract check and blocking Trivy scan inspect that image (rules A and D). Removing it belongs to `IMP-024`.
- Build once, promotion, or staging (`IMP-024`).
- Pinning Actions by SHA, unpinned `docs-check-reusable.yml@main`, minimal `permissions`, and the pin of the `pf-svc-common` checkout inside the reusable workflow (`IMP-025` first slice).
- The gateway proxy deploy: scanning the deployed artifact, branch guard, IAM (`IMP-048`).
- The race between `pf-db` migration and service deploys, and a protected environment for `migrate` (`IMP-049`).
- Python version alignment and the lockfile in the Dockerfiles (`IMP-050`).
- Pinning `pf-db` in the test checkout: accepted as a recorded residual risk (coupled with `IMP-044`).
- New contract or smoke suites on PR for `pf-postman` (`IMP-037`, `IMP-011`); shellcheck in the first cut; paid runners; new GCP resources.

## Affected repositories

`pf-svc-common`, `pf-svc-user`, `pf-svc-income`, `pf-svc-reference`, `pf-db`, `pf-sheets`, `pf-postman`, `pf-improvements`. `pf-base` and `pf-svc-gateway-proxy` appear in the investigation matrix only.

## Current behavior

Inventory by three read-only readers on 2026-12-12, to be re-verified (and refreshed after `IMP-025`, `IMP-036`, and `IMP-044`) in the investigation. Branch protection read with `gh`: on all ten repositories `main` requires strict status checks, no approvals, and enforces admins.

- The services call `modules/pf-svc-common/.github/workflows/deploy-reusable.yml` (pinned to a SHA) on `pull_request` and on push to `main`. Its `test` job (`:210-286`) runs the same commands in both events. Post-merge only: the secret pre-flight (`:418-492`, `continue-on-error`, references the retired `api_key_secret_name`), the Artifact Registry scanning guard (`:496-517`), revision and traffic verification (`:674-708`), and the `/health` smoke test (`:769-878`).
- `pf-svc-common` has no workflow that validates `deploy-reusable.yml` before it reaches three production deploys.
- `test` installs without the lockfile (`setup-python-deps/action.yml:39`) and checks out `pf-svc-common` and `pf-db` at their default branch (`deploy-reusable.yml:222-252`).
- `pf-db` `deploy.yml`: job `check` ("Database migration validation") runs on PR and on push; job `migrate` is push only and re-verifies against production (step "Run migrations"); the earlier line numbers moved on 2026-12-28. After `IMP-044`, `check` also runs the downgrade and real-seed acceptance checks; they are PR validation and must stay in a required PR check.
- `pf-sheets` `deploy.yml:97-98` repeats lint and tests on push; `pf-postman` `sync-postman.yml` repeats `validate.yml` and `jq` again inside the publish jobs; `pf-improvements` `improvement-validation.yml` repeats on push.
- Not verifiable from the repositories: live GCP state, the recent results of the secret pre-flight, and the environment protection rules.

## Constraints

- Every merge to a service `main` is a production deploy; a change to the shared workflow reaches three services. Bump the pin one consumer at a time; rolling back is reverting the pin.
- A job skipped by `if:` counts as success for a required check. Do not condition the jobs that feed required checks without proof that they run on PRs.
- A required check that never triggers stays "Expected" and blocks merges: no `paths` filter on a required check, and add a new required check in two steps.
- Renaming a job can break required check names; update branch protection in the same change window.
- No new infrastructure or recurring cost.

## Acceptance criteria

1. In each changed repository, no post-merge job repeats a validation; each remaining step carries its A, B, C, or D label in the plan's mapping table.
2. Each removed step maps to a named required PR check that proves the same thing with the same inputs. The residual `pf-db` pin risk is recorded.
3. For each changed repository, a linked PR run shows the jobs that feed required checks executing (not skipped by `if:`, with non-empty steps). Required checks per repository are listed before and after, and PRs can still merge.
4. No guard remains with `continue-on-error` or unable to fail. The secret pre-flight is either blocking, backed by evidence from recent runs, or removed.
5. In `pf-svc-common`, `actionlint` (version or checksum pinned, no `paths` filter) is a required check with a stable name, reported green on a second PR before it became required, and documented in its `AGENTS.md`; removing it from the required list is the rollback.
6. It is documented, and applied on the first real bump, that no consumer raises the `pf-svc-common` SHA without a green bump PR.
7. The first post-merge deploy of each service and the first `pf-db` migration complete successfully with the new pipeline, with runs linked.
8. No security gate is lost: the blocking Trivy scan and the schema-contract check still inspect the image that is deployed (run linked).
9. Merge-to-production wall-clock time per service is recorded before and after.

## Owner decisions (2026-12-12)

Full scope (not the minimal variant); the proxy, the migration race, and image reproducibility are separate improvements (`IMP-048`, `IMP-049`, `IMP-050`); the pin of the `pf-svc-common` checkout joins the `IMP-025` first slice; the residual `pf-db` pin risk is accepted and recorded.

Discovered in: the owner's review of GitHub Actions workflows, 2026-12-12.
