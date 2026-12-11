# Recommendation: GCP project id externalization

Date: 2026-12-10

Status: proposed; authorization pending

Level: L

Define the project id once as a GitHub Actions organization variable and derive all
project-specific values from it.

## Design

1. **Variable.** Create `GCP_PROJECT_ID` as an organization variable in `mrturo-pf`,
   available to the repositories that deploy. Use repository variables only if a
   repository must target a different project.
2. **Workflows.** Replace literals with `${{ vars.GCP_PROJECT_ID }}`. Compose
   service-account emails as
   `<name>@${{ vars.GCP_PROJECT_ID }}.iam.gserviceaccount.com`. Add an early step that
   fails when the variable is empty.
3. **Gateway configuration.** Replace the issuer and audience values in
   `pf-svc-common/gateway/openapi/pf-svc-gateway-proxy.json` with a
   `${GCP_PROJECT_ID}` placeholder. The deployment step renders it with `envsubst`
   (or an equivalent explicit replacement) and fails if a placeholder remains.
4. **Scripts.** Remove default project ids; require the variable and exit with a
   clear message when it is missing.
5. **Tests and examples.** Use `example-project`.
6. **Records.** Leave historical evidence unchanged unless separately approved.

## Alternatives considered

- **Repository secrets.** Rejected: the id is not secret, and secrets are masked in
  logs, which hinders diagnosis.
- **Leave as is.** Rejected: blocks environment separation and keeps maintainer
  identification in public files.
- **Infrastructure as code first (`IMP-022`).** Compatible: this change is a small,
  independent step that `IMP-022` can later own.

## Rollout and rollback

1. Create the organization variable.
2. Change scripts, tests, and examples (no deployment impact).
3. Change one service workflow, deploy, and verify health; repeat per service.
4. Change the gateway configuration last, with a non-production render check that
   compares the resolved issuer and audience with the current deployed values.

Rollback: revert the individual repository change; the variable can remain.

## Cost and operational impact

No cloud cost. A small CI step per workflow.

## Related improvements

- `IMP-022` centralized GCP infrastructure and `IMP-024` release and environment
  promotion: future owners of environment configuration.
- `IMP-030` AGENTS.md and README.md standard: discovered during phase 2.
