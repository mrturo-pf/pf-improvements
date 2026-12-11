# Brief: centralized GitHub repository governance

Date: 2026-12-04  
Status: proposed design baseline; authorization and implementation pending  
Level: L  
Scope: declaratively manage PF GitHub repository settings, rulesets, environments, Actions governance, and common repository files without editing every repository manually.

## Objective

Create a dedicated `pf-github-config` source of truth for GitHub governance across the PF
ecosystem. Apply safe settings centrally, detect drift, and distribute common files through
reviewable Pull Requests rather than silent overwrites.

## Required outcomes

1. Define an explicit catalog of managed PF repositories and profile-specific exceptions.
2. Manage repository settings, rulesets, environments, Actions policy, teams, and safe
   repository variables declaratively.
3. Use plans, imports, staged rollout, drift detection, and explicit production approval.
4. Keep GitHub automation keyless or GitHub-App-based; never commit PATs or service-account keys.
5. Publish reusable workflows and synchronize common files through Pull Requests.
6. Keep application code, service-specific tests, API contracts, migrations, deployment logic,
   and domain behavior in their owning repositories.
7. Separate GitHub governance from `pf-cloud-infra` GCP resource ownership.
8. Support different profiles for Python services, database, Apps Script, Postman, documentation,
   and infrastructure repositories.
9. Record sanitized plan/apply and drift evidence in the coordination Issue and this repository.

## Non-objectives

- Do not move application source code into `pf-github-config`.
- Do not replace service-owned CI or deployment workflows without an explicit migration.
- Do not store secret values, tokens, connection strings, or production payloads in configuration.
- Do not apply rules or settings to repositories outside an explicit allowlist.
- Do not silently overwrite repository files or bypass repository review.
- Do not use GitHub settings automation as a substitute for GCP infrastructure management.
- Do not add a multi-provider abstraction before a concrete provider requirement exists.

## Acceptance criteria

1. The managed repository catalog, profiles, owners, and exception model are documented.
2. A non-production plan can import and represent existing repository settings without drift caused by provider defaults.
3. Production apply requires a reviewed plan, approval, least-privilege identity, and serialized execution.
4. Rulesets prevent force-push and enforce approved required checks without locking out recovery.
5. Common files are propagated by reviewable Pull Requests and support version pinning.
6. Reusable workflows are versioned and consumers can migrate without a flag day.
7. Secrets are represented only by names/references; values never enter Git or plan artifacts.
8. Drift, unmanaged repositories, invalid exceptions, and dangerous permissions fail validation.
9. A disposable or non-production repository validates import, update, rollback, and file-sync behavior.
10. Sanitized evidence proves the workflow, access boundaries, and environment separation.
