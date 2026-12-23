# Brief: image reproducibility

Date: 2026-12-12

Status: proposed; registered after the intake review of 2026-12-12 (product review and technical review)

Level: L

Type: reliability

Scope: Make the container images that run in production reproducible and aligned with what the tests exercise: the same Python version and dependencies resolved from the lockfile.

## Objective

The dependencies in each deployed image equal the lockfile, and the Python version used to test is the one the image runs, so a green test run describes the artifact that is deployed.

## Non-objectives

- Build once, promotion, or staging (`IMP-024`).
- Pinning Actions by SHA or other supply-chain controls (`IMP-025`).
- Changing application behavior or dependency versions beyond what the lockfile already pins.
- Separating PR validation from post-merge steps (`IMP-047`).

## Affected repositories

`pf-svc-gateway-proxy`, `pf-svc-reference`, `pf-svc-income`, `pf-svc-user` (their Dockerfiles), and `pf-svc-common` (the shared test setup and the Python version used by the reusable workflow).

## Current behavior

- **Verified in the code (read-only review, 2026-12-12):** the images are built with Python 3.12 and `pip install .` without a lockfile (`pf-svc-reference/Dockerfile:2,19`, `pf-svc-gateway-proxy/Dockerfile:1,15`), while the tests run on Python 3.14 (`pf-svc-common/.github/workflows/deploy-reusable.yml:240`) and install without the lockfile (`setup-python-deps/action.yml:39`). Two builds of the same commit can resolve different dependencies. Neither the PR test nor the push test proves the artifact that is deployed.
- **Not verified:** whether the `pf-svc-user` and `pf-svc-income` Dockerfiles install from the lock. All three services have a `uv.lock`.

## Constraints

- Every service merge is a production deploy; change one service at a time.
- The Python version chosen must be supported by every dependency in the lockfiles; the direction of the alignment (images to 3.14 or tests to 3.12) is decided in the recommendation.
- No new infrastructure or paid tooling.

## Acceptance criteria

1. The decision on the Python version is recorded and applies to both the tests and the image of each service.
2. Each Dockerfile installs from the lockfile in frozen mode, and a check or a recorded run shows the installed set equals the lock.
3. One production merge per changed service completes with revision Ready, traffic, and health passing; the rollback (revert the PR) is recorded.
4. `AGENTS.md` and CI docs state the Python version and how images are installed.

Discovered in: the portfolio review of GitHub Actions workflows, 2026-12-12 (`IMP-047` intake).

## Change log

- 2026-12-18 (intake review): add `pf-ops-billing` to the affected repositories. Correction: no `uv.lock` is committed in any Python service or in `pf-db` (each ignores it in `.gitignore`), and every Dockerfile installs with `pip install .` from the floating `python:3.12-slim`. The earlier statement that the services have a `uv.lock` is wrong as a repository fact. New first slice: stop ignoring `uv.lock` and commit it (the five services and `pf-db`); the frozen install that `IMP-047` listed moves here. New criteria: base image pinned by digest with a free update path (Dependabot), a decision on `apt-get upgrade` (the Trivy scan relies on it today), and a `uv lock --check` step.

## Amendment 1 (2026-12-23, frozen by the owner the same day: "De acuerdo")

Trigger: the `IMP-064` evidence run (`scripts/quality/check-lockfiles.py` over the nine checkouts) reported `missing-lock` for six Python modules. Verified on 2026-12-23: `uv.lock` exists on disk in `pf-db`, `pf-ops-billing`, `pf-svc-gateway-proxy`, `pf-svc-income`, `pf-svc-reference` and `pf-svc-user`, but it is git-ignored in all six (`git check-ignore`), so no lock is versioned. The Dockerfiles of the five services (`pf-ops-billing`, `pf-svc-gateway-proxy`, `pf-svc-income`, `pf-svc-reference`, `pf-svc-user`) run `pip install --no-cache-dir .`, which resolves the version ranges of `pyproject.toml` at build time; `pf-db` has no Dockerfile. This settles the "Not verified" line of Current behavior: no image installs from a lock, and no CI checkout could, because the lock is not in git.

Consequence for the scope: versioning each `uv.lock` (removing it from `.gitignore` and committing it) is a precondition of this item, not a separate improvement; a lock that lives only on one machine cannot make a build reproducible. The owner chose on 2026-12-23 to carry it here instead of opening a new intake (the earlier plan to register one was dropped to avoid overlap with this item).

Added acceptance criterion (draft): WHEN a service image is built THE SYSTEM SHALL install its dependencies from a `uv.lock` that is tracked in the repository. verify: `python3 scripts/quality/check-lockfiles.py --root modules/<repo>` reports no `missing-lock` for each module, and the Dockerfile no longer runs `pip install .` without the lock. `pf-db` (no image) only needs the lock versioned, if the owner wants it.

Note: `IMP-069` (check `requirements*` files in the lockfile evidence script, deferred, trigger-gated on this item) closes unreleased if the decision here is a tracked `uv.lock`.

Related, not in scope: the `install-script` finding of `pf-sheets` is `fsevents`, an optional macOS-only dependency of the jest file watcher (checked 2026-12-23); `requirements*` files are not used by any module today.
