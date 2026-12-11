# Plan: centralized GitHub repository governance

Date: 2026-12-04  
Status: implementation pending; design and authorization required  
Level: L

## 1. Intake, ownership, and scope

- [ ] Create the GitHub coordination Issue from the Ecosystem improvement template.
- [ ] Add the improvement to the `PF Ecosystem Improvements` Project with owner, priority,
      affected repositories, blockers, and next actions.
- [ ] Authorize the `pf-github-config` repository, its maintainers, and production approval authority.
- [ ] Confirm the managed repository catalog and identify repositories that remain external.
- [ ] Document the boundary with `pf-cloud-infra`, `pf-base`, service repositories, `pf-postman`,
      and `pf-improvements`.
- [ ] Define supported Terraform, GitHub provider, Python, and reusable workflow versions.

## 2. Read-only inventory and import strategy

- [ ] Inventory repository settings, default branches, visibility, features, merge policy,
      rulesets, branch protection, environments, Actions permissions, variables, teams,
      CODEOWNERS, Dependabot, and required checks.
- [ ] Identify manual settings that must be preserved, imported, or intentionally retired.
- [ ] Identify repository-specific exceptions and document their owners and expiry/review dates.
- [ ] Classify each resource as managed, external, imported, or pending authorization.
- [ ] Record sanitized inventory evidence; never export tokens, secret values, or raw payloads.
- [ ] Define the initial allowlist and fail closed for repositories outside it.

## 3. Configuration repository foundation

- [ ] Create `pf-github-config` with local `AGENTS.md`, README, CODEOWNERS, and contribution policy.
- [ ] Add schemas for repository catalog, profiles, rulesets, environments, workflows, and exceptions.
- [ ] Add profiles for `service-python`, `database`, `apps-script`, `postman`, `documentation`,
      and `infrastructure` repositories.
- [ ] Add deterministic config validation for unknown repositories, duplicate ownership,
      unsafe permissions, wildcard targets, and expired exceptions.
- [ ] Pin Terraform and GitHub provider versions and document upgrade policy.
- [ ] Add plan/apply/runbook documentation and no-secret rules.

## 4. Terraform GitHub management

- [ ] Add Terraform roots for non-production and production GitHub environments or equivalent
      state isolation.
- [ ] Configure remote state with versioning, access control, recovery, and serialized updates.
- [ ] Import existing repository settings before applying desired state.
- [ ] Manage repository settings, merge policy, rulesets, required checks, environments,
      reviewers, teams, and safe variables through small auditable modules.
- [ ] Add provider policies preventing public backend-like repositories, wildcard principals,
      unrestricted Actions permissions, force-push rules, and accidental repository deletion.
- [ ] Add import, update, rollback, and state recovery documentation.

## 5. Identity, permissions, and approvals

- [ ] Create or authorize a repository-scoped GitHub App for configuration management.
- [ ] Separate read-only plan, settings apply, and file-sync permissions.
- [ ] Configure OIDC/WIF where external cloud access is required; prohibit long-lived PATs and
      service-account key files.
- [ ] Require a reviewed plan, merged Pull Request, explicit production approval, and serialized
      apply for production settings.
- [ ] Define break-glass access, audit logging, and credential rotation.
- [ ] Ensure plan artifacts and workflow logs never contain secret values.

## 6. Reusable workflows and file synchronization

- [ ] Define versioned reusable workflows for shared Python checks, documentation checks,
      duplicate-code checks, and Cloud Run deployment handoff where appropriate.
- [ ] Keep consumer workflows as thin callers with explicit permissions and pinned references.
- [ ] Create templates for CODEOWNERS, Dependabot, SECURITY, CONTRIBUTING, and common metadata.
- [ ] Render changed files deterministically and open one reviewable Pull Request per affected repo.
- [ ] Never overwrite consumer files silently; support opt-out or documented exception paths.
- [ ] Add sync status, source version, and reconciliation guidance to generated files.
- [ ] Test incompatible template changes and rollback of a synchronized Pull Request.

## 7. Drift, policy, and operations

- [ ] Add scheduled read-only drift detection for managed repositories and rulesets.
- [ ] Fail validation for unmanaged repositories in the declared PF catalog, unsafe exceptions,
      missing required checks, or public workflows with excessive permissions.
- [ ] Add a dry-run mode that produces a settings diff and rendered-file preview without writes.
- [ ] Add audit evidence for every apply and synchronization Pull Request.
- [ ] Define recovery for failed apply, partially synchronized repos, revoked App access, and
      provider/API incompatibility.
- [ ] Document how to onboard a new repository and retire an existing one.

## 8. Validation and rollout

- [ ] Validate schemas, Terraform format, provider initialization, policy checks, and workflow lint.
- [ ] Test import and no-op plan against a disposable repository.
- [ ] Test settings update and rollback in non-production.
- [ ] Test ruleset positive and negative cases, including force-push rejection and required checks.
- [ ] Test reusable workflow consumption from a pinned version.
- [ ] Test file synchronization creates a Pull Request and preserves local exceptions.
- [ ] Test secret redaction in plan artifacts and logs.
- [ ] Publish sanitized evidence and update the coordination Issue.

## Delivery order

1. Authorize the improvement, repository, owners, catalog, and environment model.
2. Perform the read-only GitHub inventory and classify existing settings.
3. Create the configuration repository, schemas, profiles, validation, and documentation.
4. Bootstrap identities, state, GitHub App permissions, and approval environments.
5. Import non-production repositories and prove a no-op plan.
6. Manage one repository from each profile and validate rollback/drift behavior.
7. Introduce reusable workflows and synchronization Pull Requests by cohort.
8. Import and manage the remaining allowlisted repositories.
9. Promote production settings only after reviewed plans and explicit approval.
10. Publish evidence, document operations, and transition routine governance to `pf-github-config`.
