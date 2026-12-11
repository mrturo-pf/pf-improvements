# Plan: GCP project id externalization

Date: 2026-12-10

Status: implementation pending; authorization required

Level: L

## Coordination gates

- [ ] Open the coordination Issue and add it to the `PF Ecosystem Improvements` Project.
- [ ] Decide organization-level versus repository-level variables.
- [ ] Create the `GCP_PROJECT_ID` GitHub Actions variable (explicit authorization).

## Phase 1 — No deployment impact

- [ ] `pf-svc-gateway-proxy`: placeholder in `README.md` and `tests/test_proxy.py`.
- [ ] `pf-db`: placeholder in the two usage comments.
- [ ] `pf-base`: require the variable in `scripts/imp016-api-key-boundary-tests.sh` and
      `scripts/gcp/migrate-pf-svc-reference-secrets.sh`; placeholder in
      `scripts/local/identity-platform-demo/README.md`.
- [ ] `pf-improvements`: require the variable in
      `scripts/audit-imp019-secret-access-logs.sh`.

## Phase 2 — Service workflows

- [ ] `pf-svc-reference`: compose service accounts from `vars.GCP_PROJECT_ID`; deploy;
      verify health.
- [ ] `pf-svc-income`: same; deploy; verify health.
- [ ] `pf-svc-gateway-proxy`: same, including the Identity Platform audience; deploy;
      verify health and authenticated routing.

## Phase 3 — Gateway configuration

- [ ] `pf-svc-common`: placeholder in the gateway OpenAPI document and an explicit
      render step that fails on unresolved placeholders.
- [ ] Non-production render check: resolved issuer and audience match the deployed
      configuration.
- [ ] Deploy the gateway configuration and run the authenticated smoke tests.

## Validation

- [ ] Search finds no hard-coded project id in workflows, gateway configuration,
      scripts, tests, or examples.
- [ ] Each affected service has one successful deployment after its change.

## Rollback

Revert the affected repository change and redeploy. Keep the variable.
