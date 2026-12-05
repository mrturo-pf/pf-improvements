# Investigation: centralized GitHub repository governance

Date: 2026-12-04  
Status: approved for artifact creation; implementation and authorization pending  
Level: L

## Problem statement

The PF ecosystem contains independent repositories with repeated GitHub configuration:
branch protection, repository settings, Actions permissions, environments, reusable
workflow references, CODEOWNERS, Dependabot, and common documentation. The configuration
is currently distributed across repositories and manual GitHub settings. This makes drift
likely and requires the same governance change to be implemented repository by repository.

The desired outcome is a reviewed, declarative source of truth that can configure GitHub
repositories consistently without moving application code, service-owned CI logic, database
migrations, or deployment ownership out of their current repositories.

## Current ecosystem scope

The initial managed repository catalog is expected to include:

- `pf-base`;
- `pf-db`;
- `pf-svc-reference`;
- `pf-svc-income`;
- `pf-svc-gateway-proxy`;
- `pf-svc-user`;
- `pf-sheets`;
- `pf-svc-common`;
- `pf-postman`;
- `pf-improvements`.

The catalog must be explicit. A repository must not become managed merely because it is
found by an organization-wide wildcard.

## Ownership boundary

`pf-github-config` (or an approved equivalent) owns declarative GitHub organization and
repository governance, including repository settings, rulesets, environments, Actions
permissions, repository variables, teams, and reusable workflow distribution.

Application repositories continue to own:

- application source code and tests;
- service-specific workflows and deployment logic;
- API, schema, migration, and runtime documentation;
- domain authorization and operational behavior;
- service-specific exceptions, subject to review.

`pf-cloud-infra` owns GCP resources and Terraform state. It may consume GitHub OIDC/WIF
outputs, but it must not become the owner of general GitHub repository settings.

## Configuration categories

### Declarative GitHub settings

Manage through the GitHub API or the Terraform GitHub provider:

- repository visibility and features;
- default branch and merge policy;
- automatic branch deletion;
- rulesets and required status checks;
- environments and required reviewers;
- Actions permissions and workflow approval policy;
- repository variables that are safe to declare;
- teams, repository access, and CODEOWNERS ownership metadata;
- Dependabot and security feature settings.

### Distributed repository files

Manage through reusable workflows or synchronization Pull Requests:

- `.github/workflows/` caller files;
- `.github/dependabot.yml`;
- `CODEOWNERS`;
- `SECURITY.md` and `CONTRIBUTING.md` fragments;
- shared validation configuration where the repository agrees to consume it.

Files must not be overwritten silently. A central change should render a branch and open
a Pull Request in each affected repository.

## Security and safety findings

- Configuration files must contain names, policies, and references, never secret values.
- GitHub encrypted secrets remain in GitHub Secrets or an approved external secret manager.
- Runtime and deploy identities must use OIDC/WIF; long-lived PATs and service-account key
  files are prohibited for automation.
- Terraform or GitHub App permissions must be least privilege and separated between plan,
  apply, and repository-file synchronization.
- Production ruleset changes require a reviewed plan and explicit approval.
- Import existing settings before applying a desired state to avoid accidental replacement.
- The first rollout must be allowlist-based and staged; no organization-wide wildcard apply.

## Options considered

### Option A: GitHub Terraform provider

Use the official GitHub Terraform provider for repository settings, rulesets, environments,
teams, and selected Actions configuration. This provides plans, drift detection, import, and
reviewable changes. It is the recommended foundation for settings with stable provider support.

### Option B: GitHub App plus declarative reconciler

Use a least-privilege GitHub App and a small Python reconciler that reads YAML and applies
GitHub API changes. This is appropriate for settings not represented well by Terraform and
for opening synchronization Pull Requests. It introduces custom code and must have a dry-run,
state comparison, retry, and audit model.

### Option C: Template repository only

Use a template repository or copied files. This helps bootstrap new repositories but does not
reliably manage existing repository settings, rulesets, environments, or drift. It is useful
as a supplemental mechanism, not as the system of record.

## Recommended direction

Use a hybrid model:

1. Terraform GitHub provider for declarative GitHub settings and access policy.
2. A small, allowlist-driven synchronizer for repository files that opens Pull Requests.
3. Reusable GitHub Actions workflows for shared CI/deployment behavior.
4. GitHub App or OIDC-backed automation with separate plan/apply/sync permissions.

The source of truth should be a dedicated `pf-github-config` repository. A new improvement
is required because this scope is not GCP infrastructure and must not be hidden inside
`IMP-023`.
