# Recommendation: centralized GitHub repository governance

Date: 2026-12-04  
Status: proposed; authorization and implementation pending  
Level: L

## Recommendation

Create `pf-github-config` as an independent repository that owns declarative GitHub governance
for the PF ecosystem. Use the official GitHub Terraform provider for stable repository settings,
rulesets, environments, teams, and access policy. Use a small allowlist-driven synchronizer for
common repository files and have it open Pull Requests rather than overwriting files directly.

Use reusable GitHub Actions workflows for shared checks and deployment mechanics. Keep the
consumer repositories responsible for their source code, service-specific tests, API/schema
contracts, migrations, and domain or deployment behavior.

## Repository boundary

`pf-github-config` should manage:

- an explicit repository catalog and repository profiles;
- repository settings and merge policy;
- branch rulesets and required checks;
- GitHub Environments, reviewers, and safe variables;
- Actions permissions and OIDC/WIF trust configuration;
- teams, CODEOWNERS ownership metadata, and access policy;
- reusable workflow versions;
- common-file templates and synchronization Pull Requests;
- drift, policy, and unmanaged-repository checks.

It must not manage GCP resources, Terraform state for GCP, application code, service schemas,
service-specific API behavior, database credentials, or secret values. `pf-cloud-infra` remains
the owner of GCP infrastructure.

## Configuration model

Use explicit YAML or HCL inputs, for example:

```yaml
repositories:
  pf-svc-user:
    profile: service-python
    ruleset: service-main
    environments: [dev, prod]
    workflows: [python-checks, cloud-run-deploy]
    exceptions: []
```

Profiles should define defaults while repository entries remain authoritative for explicit
exceptions. Unknown repositories, undeclared exceptions, wildcard targets, and unsafe settings
must fail validation.

## Apply model

```text
config change
  -> Pull Request in pf-github-config
  -> format, schema, policy, and Terraform validation
  -> Terraform plan and rendered-file preview
  -> human review
  -> approved apply for GitHub settings
  -> synchronization Pull Requests for repository files
  -> consumer CI and merge
```

Use separate identities and permissions for plan, apply, and file synchronization. Prefer a
GitHub App with repository-scoped permissions or OIDC-supported automation over a personal PAT.

## Environments and rollout

Start with a non-production organization or disposable repositories. Import existing settings
before managing them. Roll out by profile and repository cohort, not all repositories at once.
Use separate GitHub Environments for `dev` and `prod`; production changes require explicit
approval and a reviewed plan artifact. Keep a break-glass recovery procedure outside normal
automation.

## Secrets

Configuration may declare that a secret or variable is required, but never stores its value.
Secret values remain in GitHub encrypted secrets or the approved external secret manager. Plan
and rendered-file artifacts must redact secret names where they would reveal sensitive topology,
and must never contain token values.

## Cost and alternatives

The cheapest viable implementation is GitHub Actions plus the Terraform provider and a small
synchronizer. A managed GitHub App avoids a standing personal credential and keeps the runtime
scale-to-zero. A template repository alone is cheaper initially but cannot represent settings,
rulesets, environments, or drift, so it is only a supplemental bootstrap mechanism.
