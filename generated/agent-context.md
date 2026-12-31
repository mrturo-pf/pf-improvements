# Generated PF Improvement Context

> Generated from `improvements.json`. Do not edit manually.

- Schema version: `1`
- Items: `84`

## Improvement references

Current status, priority, and progress are authoritative in the GitHub Project.
Query the Project before making planning decisions; this generated file stores no task state.

### HIST-007 — pf-svc-income-renaming

- Level: `L`; type: `unclassified`
- Owner: `pf-base`
- Affected: `pf-svc-income`, `pf-db`, `pf-svc-common`, `pf-rates`, `pf-sheets`
- Next action: Schema/ORM compatibility slice and production smoke validation complete; continue the authorized pf-payroll to pf-svc-income identity cutover with GCP resources, consumers, rollback window, and cleanup evidence
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-007-pf-svc-income-renaming/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/11

### HIST-008 — gcp-scheduler-credential-exposure

- Level: `L`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: none
- Next action: Investigation and remediation evidence closed; follow-up OIDC hardening is tracked separately as IMP-009
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-008-gcp-scheduler-credential-exposure/investigation.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/12

### HIST-009 — employers-contracts-maintenance

- Level: `L`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: `pf-db`
- Next action: Code, migration, tests, API contract, and production deployment evidence completed
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-009-employers-contracts-maintenance/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/13

### HIST-010 — health-additional-uf-mismatch

- Level: `L`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: `pf-rates`
- Next action: Investigation says production issue resolved; one reference-data decision remains deliberately non-actionable
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-010-health-additional-uf-mismatch/investigation.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/14

### HIST-011 — payroll-operations-endpoint-usage

- Level: `L`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: `pf-base`, `pf-db`, `pf-rates`, `pf-sheets`
- Next action: Current OpenAPI/docs/Postman surface reconciled; historical traffic retained as context
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-011-payroll-operations-endpoint-usage/investigation.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/15

### HIST-012 — cli-removal

- Level: `L`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: none
- Next action: Removed in `3e9acb6`; CI/deploy run `37169399930` passed
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-012-cli-removal/investigation.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/16

### HIST-013 — future-increase-ipc-extrapolation

- Level: `M`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: none
- Next action: Code paths `_extrapolate_cycle_ratio` and `_apply_ipc_step` are present; included in deployed descendant `50e7bb5`, run `37128861113` passed
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-013-future-increase-ipc-extrapolation/recommendation.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/17

### HIST-014 — net-pay-prediction-reimplementation

- Level: `M`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: `pf-rates`
- Next action: Deployed with successful run `36933676711`; later improvements remain subject to their own release evidence
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-014-net-pay-prediction-reimplementation/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/18

### HIST-015 — pay-period-columns-removal

- Level: `L`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: `pf-db`
- Next action: Migration and consumer implementation are historical; current code is the contract
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-015-pay-period-columns-removal/recommendation.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/19

### HIST-016 — payroll-update-delete

- Level: `L`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: none
- Next action: Commit `7db5d3b`; CI/deployment run `37219998220` passed
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-016-payroll-update-delete/recommendation.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/20

### HIST-017 — payroll-natural-key-conflict

- Level: `L`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: none
- Next action: Implementation, tests, API docs, Postman, CI and deployment evidence completed
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-017-payroll-natural-key-conflict/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/21

### HIST-018 — pdf-import

- Level: `L`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: `pf-rates`
- Next action: Living action plan records implementation and validation
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-018-pdf-import/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/22

### HIST-019 — pdf-template-management

- Level: `L`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: `pf-db`
- Next action: Living plan records schema and consumer follow-ups
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-019-pdf-template-management/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/23

### HIST-020 — pf-rates-batch-lookup

- Level: `L`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: `pf-rates`
- Next action: Implemented in `4ecaaa2`, coverage in `acc49da`; release/deploy run `37166988500` passed after the initial feature run failed
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-020-pf-rates-batch-lookup/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/24

### HIST-021 — spreadsheet-export

- Level: `M`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: none
- Next action: Living plan records implementation corrections and live verification
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/HIST-021-spreadsheet-export/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/25

### IMP-001 — scheduler-credential-exposure-remediation

- Level: `L`; type: `unclassified`
- Owner: `pf-payroll`
- Affected: `pf-base`
- Next action: Credential remediation and validation completed; residual historical log limitation accepted; OIDC remains separate
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-001-scheduler-credential-exposure-remediation/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/5

### IMP-002 — neon-credential-and-backup-hardening

- Level: `L`; type: `unclassified`
- Owner: `pf-db`
- Affected: `pf-base`, `pf-payroll`, `pf-rates`
- Next action: Backup/restore, dump/credential cleanup, ownership migration, and runtime cutover complete; provider-managed role residual risk accepted
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-002-neon-credential-and-backup-hardening/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/10

### IMP-003 — database-runtime-role-hardening

- Level: `L`; type: `unclassified`
- Owner: `pf-db`
- Affected: `pf-payroll`, `pf-rates`, `pf-base`
- Next action: Superseded by IMP-002, which implemented and evidenced the role hardening; retained for historical traceability
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-003-database-runtime-role-hardening/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/7

### IMP-004 — pf-rates-database-secret-access-review

- Level: `M`; type: `unclassified`
- Owner: `pf-rates`
- Affected: `pf-db`, `pf-rates`, `pf-base`
- Next action: Scoped IAM mutation complete and verified; post-mutation health and authenticated read passed
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-004-pf-rates-database-secret-access-review/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/8

### IMP-005 — cloud-deployer-identity-hardening

- Level: `L`; type: `unclassified`
- Owner: `pf-svc-common`
- Affected: `pf-base`, `pf-db`, `pf-rates`, `pf-payroll`
- Next action: WIF production deployments and smoke tests passed; legacy keys/grants removed; cleanup evidence recorded
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-005-cloud-deployer-identity-hardening/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/6

### IMP-006 — ecosystem-http-error-baseline

- Level: `M`; type: `observability`
- Owner: `pf-base`
- Affected: `pf-svc-reference`, `pf-svc-income`, `pf-sheets`
- Next action: Define error categories, evidence requirements, and monitoring outputs.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-006-ecosystem-http-error-baseline/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/1

### IMP-007 — cloud-run-observability-and-capacity

- Level: `M`; type: `reliability`
- Owner: `pf-svc-common`
- Affected: `pf-db`, `pf-svc-reference`, `pf-svc-income`
- Next action: Closed with bounded-evidence limitation: pf-svc-income scale-out was observed, while pf-svc-reference scale-out was not observed under the approved bounded load; no Cloud Run defect was confirmed.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-007-cloud-run-observability-and-capacity/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/2

### IMP-008 — database-identifier-length-policy

- Level: `M`; type: `unclassified`
- Owner: `pf-db`
- Affected: `pf-base`, `pf-payroll`
- Next action: Policy and validator complete; local quality validation passed; commit/push/CI evidence pending; physical rename migration delegated
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-008-database-identifier-length-policy/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/9

### IMP-009 — scheduler-oidc-hardening

- Level: `M`; type: `security`
- Owner: `pf-svc-income`
- Affected: `pf-base`, `gcp-scheduler-runner`
- Next action: Create a separate OIDC design only when explicitly authorized.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-009-scheduler-oidc-hardening/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/3

### IMP-010 — ecosystem-improvement-tracking-migration

- Level: `L`; type: `process`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-db`, `pf-svc-reference`, `pf-svc-income`, `pf-sheets`, `pf-svc-common`
- Next action: Validate generated context and repository automation before historical migration.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-010-ecosystem-improvement-tracking-migration/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/4

### IMP-011 — api-endpoint-coverage-and-postman-automation

- Level: `L`; type: `testing`
- Owner: `pf-postman`
- Affected: `pf-postman`, `pf-svc-reference`, `pf-svc-income`, `pf-sheets`
- Next action: Approve the layered coverage, assertion, Newman, fixture, and safety design before implementation
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-011-api-endpoint-coverage-and-postman-automation/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/35

### IMP-012 — gcp-pf-payroll-identity-residue-cleanup

- Level: `L`; type: `security`
- Owner: `pf-base`
- Affected: `pf-svc-income`, `pf-rates`
- Next action: Closed: legacy secret deleted; active GCP resource names verified clean; historical Asset Inventory key records accepted as audit history.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-012-gcp-pf-payroll-identity-residue-cleanup/plan.md
- Issue: pending coordination issue

### IMP-013 — pf-svc-reference-to-reference

- Level: `L`; type: `data/schema`
- Owner: `pf-base`
- Affected: `pf-svc-reference`, `pf-db`, `pf-svc-common`, `pf-svc-income`, `pf-sheets`, `pf-postman`
- Next action: Inventory consumers and prepare the reversible RAT_* to REF_* migration before execution.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-013-pf-rates-to-reference/plan.md
- Issue: pending coordination issue

### IMP-014 — backend-request-correlation-id

- Level: `M`; type: `observability`
- Owner: `pf-base`
- Affected: `pf-svc-reference`, `pf-svc-income`, `pf-postman`
- Next action: Completed: both backend services deployed with request correlation and production log propagation validated.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-014-backend-request-correlation-id/plan.md
- Issue: pending coordination issue

### IMP-015 — gcp-native-api-gateway

- Level: `L`; type: `architecture`
- Owner: `pf-svc-common`
- Affected: `pf-svc-common`, `pf-svc-reference`, `pf-svc-income`, `pf-postman`
- Next action: Completed: gateway facade, proxy, route map, IAM enforcement, service migration, acceptance validation, and rollback evidence recorded.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-015-gcp-native-api-gateway/plan.md
- Issue: pending coordination issue

### IMP-016 — gateway-api-key-ownership

- Level: `L`; type: `security`
- Owner: `pf-svc-common`
- Affected: `pf-svc-common`, `pf-svc-gateway-proxy`, `pf-svc-reference`, `pf-svc-income`, `pf-postman`
- Next action: Completed: gateway-owned API-key enforcement, service removal, IAM boundary, Postman integration, and direct income-to-reference identity flow are deployed; residual revocation, restriction, rollback, and documentation risks are accepted operational follow-up.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-016-gateway-api-key-ownership/plan.md
- Issue: pending coordination issue

### IMP-021 — multi-user-workspaces

- Level: `L`; type: `architecture`
- Owner: `pf-base`
- Affected: `pf-db`, `pf-postman`, `pf-svc-user`, `pf-svc-income`, `pf-svc-reference`, `pf-svc-gateway-proxy`, `pf-svc-common`
- Next action: Released on 2026-12-12. Registration stays closed and the allowlist must not be widened until the IMP-040 gate passes; follow-ups are tracked as IMP-034 to IMP-040.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-021-multi-user-workspaces/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/44

### IMP-022 — pf-cloud-infra

- Level: `L`; type: `architecture`
- Owner: `pf-cloud-infra`
- Affected: `pf-cloud-infra`, `pf-base`, `pf-db`, `pf-svc-user`, `pf-svc-gateway-proxy`, `pf-svc-income`, `pf-svc-reference`, `pf-postman`
- Next action: Authorize the centralized pf-cloud-infra design, create the repository, and perform a read-only GCP resource inventory before bootstrapping Terraform state.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-022-pf-cloud-infra/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/45

### IMP-023 — github-repository-governance

- Level: `L`; type: `process`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-db`, `pf-svc-reference`, `pf-svc-income`, `pf-svc-gateway-proxy`, `pf-svc-user`, `pf-sheets`, `pf-svc-common`, `pf-postman`, `pf-improvements`
- Next action: Authorize the dedicated pf-github-config repository, create the coordination Issue, and perform a read-only inventory of managed GitHub repositories and settings.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-023-github-repository-governance/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/46

### IMP-024 — release-environment-promotion

- Level: `L`; type: `process`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-db`, `pf-svc-user`, `pf-svc-gateway-proxy`, `pf-svc-income`, `pf-svc-reference`, `pf-postman`, `pf-svc-common`
- Next action: Define the release manifest, compatibility gates, immutable artifact promotion, and rollback boundaries after IMP-022/024/026 foundations.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-024-release-environment-promotion/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/47

### IMP-025 — cicd-supply-chain-security

- Level: `L`; type: `process`
- Owner: `pf-base`
- Affected: `pf-github-config`, `pf-cloud-infra`, `pf-db`, `pf-svc-reference`, `pf-svc-income`, `pf-svc-gateway-proxy`, `pf-svc-user`, `pf-sheets`, `pf-postman`
- Next action: Inventory CI/CD supply-chain risks and implement pinned Actions, least privilege, provenance, SBOM, and secret controls.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-025-cicd-supply-chain-security/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/48

### IMP-026 — service-catalog-ownership

- Level: `L`; type: `process`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`, `pf-cloud-infra`, `pf-github-config`, `pf-db`, `pf-svc-reference`, `pf-svc-income`, `pf-svc-gateway-proxy`, `pf-svc-user`, `pf-sheets`, `pf-postman`
- Next action: Define the sanitized operational catalog schema and inventory current repositories, services, resources, owners, and dependencies.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-026-service-catalog-ownership/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/49

### IMP-027 — policy-as-code

- Level: `L`; type: `process`
- Owner: `pf-base`
- Affected: `pf-cloud-infra`, `pf-github-config`, `pf-db`, `pf-svc-reference`, `pf-svc-income`, `pf-svc-gateway-proxy`, `pf-svc-user`, `pf-postman`
- Next action: Inventory cross-repository rules and implement advisory policy checks before making stable checks release-blocking.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-027-policy-as-code/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/50

### IMP-028 — disaster-recovery-restore-drills

- Level: `L`; type: `process`
- Owner: `pf-base`
- Affected: `pf-db`, `pf-cloud-infra`, `pf-github-config`, `pf-svc-user`, `pf-svc-gateway-proxy`, `pf-svc-income`, `pf-svc-reference`
- Next action: Define recovery objectives and perform the first non-production restore drill for state, database, runtime, routing, and scheduling.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-028-disaster-recovery-restore-drills/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/51

### IMP-029 — scheduler-workload-authentication

- Level: `L`; type: `security`
- Owner: `pf-base`
- Affected: `gcp-scheduler-runner`, `pf-svc-gateway-proxy`, `pf-svc-reference`, `pf-postman`
- Next action: Released on 2026-12-14. Follow-ups: record one production proxy_request_completed line with latency_ms, identify the Google service agent holding run.invoker on the proxy, then start IMP-045 and IMP-046.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-029-scheduler-workload-authentication/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/55

### IMP-030 — agents-readme-standard

- Level: `L`; type: `documentation`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-db`, `pf-svc-reference`, `pf-svc-income`, `pf-svc-user`, `pf-svc-gateway-proxy`, `pf-svc-common`, `pf-sheets`, `pf-postman`, `pf-improvements`
- Next action: Open the intake Issue, decide the shared-rule linking style and drift-check ownership, then correct the contradictory AGENTS.md and README.md statements.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-030-agents-readme-standard/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/54

### IMP-031 — user-correlation-and-membership-authorization

- Level: `M`; type: `api/contract`
- Owner: `pf-svc-user`
- Affected: `pf-svc-user`, `pf-postman`
- Next action: Confirm intended leave semantics and status code for WORKSPACE_ADMIN_REQUIRED, then implement X-Request-ID middleware with tests.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-031-user-correlation-and-membership-authorization/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/57

### IMP-032 — real-employment-data-removal

- Level: `L`; type: `privacy`
- Owner: `pf-db`
- Affected: `pf-db`, `pf-svc-income`, `pf-postman`, `pf-improvements`
- Next action: Confirm the production template exists (read-only), then decide where the private template definition is stored.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-032-real-employment-data-removal/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/59

### IMP-033 — gcp-project-id-externalization

- Level: `L`; type: `operations`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-svc-gateway-proxy`, `pf-svc-income`, `pf-svc-reference`, `pf-svc-common`, `pf-db`, `pf-improvements`
- Next action: Decide organization-level versus repository-level variables, then apply phase 1 (scripts, tests, examples).
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-033-gcp-project-id-externalization/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/60

### IMP-034 — income-per-user-uniqueness

- Level: `L`; type: `data/schema`
- Owner: `pf-db`
- Affected: `pf-db`, `pf-svc-income`, `pf-postman`
- Next action: Decide the uniqueness and error model (same-user duplicate status code, case-insensitive employer names) and write the recommendation.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-034-income-per-user-uniqueness/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/69

### IMP-035 — proxy-legacy-invoker-cleanup

- Level: `M`; type: `security`
- Owner: `pf-svc-gateway-proxy`
- Affected: `pf-svc-gateway-proxy`
- Next action: Re-verify that nothing uses `pf-api-gateway`, revoke the binding on the proxy service with the rollback command ready, and record sanitized evidence.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-035-proxy-legacy-invoker-cleanup/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/73

### IMP-036 — backend-user-context-trust-model

- Level: `L`; type: `security`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-svc-gateway-proxy`, `pf-svc-income`, `pf-svc-user`, `pf-svc-reference`, `pf-svc-common`
- Next action: Approved 2026-12-25 (first cut at Queue rank 16, 3-4 d). Start with step 1 (the proxy adds X-PF-Proxy-Token), then the pf-svc-user middleware and the narrower deployer IAM; see the plan.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-036-backend-user-context-trust-model/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/74

### IMP-037 — postman-collection-hygiene

- Level: `M`; type: `tooling`
- Owner: `pf-postman`
- Affected: `pf-postman`
- Next action: Confirm nothing still injects `pf-svc-api-key`, then re-sort the collection in a dedicated change (the existing order puts `pf-svc-reference` before `pf-sheets`) and remove the retired variable and text.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-037-postman-collection-hygiene/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/75

### IMP-038 — income-cold-start-latency

- Level: `M`; type: `performance`
- Owner: `pf-svc-income`
- Affected: `pf-svc-income`, `pf-svc-gateway-proxy`, `pf-svc-common`
- Next action: Measure per-revision start time and the probe contribution, then compare options (probe period, image start time, connection setup) with their cost impact before changing anything; `min-instances` above zero is a cost decision.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-038-income-cold-start-latency/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/76

### IMP-039 — deferred-multi-user-validation

- Level: `L`; type: `testing`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-svc-gateway-proxy`, `pf-svc-user`, `pf-svc-income`, `pf-postman`
- Next action: Decide the lowest-cost way to obtain independent identities (an isolated environment versus controlled deployed checks), estimate its cost, and write the recommendation.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-039-deferred-multi-user-validation/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/77

### IMP-040 — allowlist-expansion-gate

- Level: `M`; type: `process`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-svc-user`
- Next action: Write the gate checklist (prerequisites, evidence required, who approves) and require its completion before any allowlist change.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-040-allowlist-expansion-gate/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/78

### IMP-041 — user-service-hardening

- Level: `M`; type: `security`
- Owner: `pf-svc-user`
- Affected: `pf-svc-user`
- Next action: Re-verify each reported gap in the code, then write the recommendation. The invitation-acceptance binding is the priority: it is a prerequisite for widening the allowlist (IMP-040).
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-041-user-service-hardening/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/80

### IMP-042 — proxy-context-cache-binding

- Level: `L`; type: `security`
- Owner: `pf-svc-gateway-proxy`
- Affected: `pf-svc-gateway-proxy`
- Next action: Re-verify the reported gap in `pf_svc_gateway_proxy/main.py` (the cache-hit path re-checks the status but not the user id), add a failing test, then fix it.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-042-proxy-context-cache-binding/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/81

### IMP-043 — gateway-config-drift-check

- Level: `M`; type: `operations`
- Owner: `pf-svc-common`
- Affected: `pf-svc-common`
- Next action: Released on 2026-12-16. Follow-ups: the first real apply (IMP-056 step 7) records the verified write-side flags, quota and cost; the owner checks the expected service account once against IAM and decides the required check around 2026-12-30.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-043-gateway-config-drift-check/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/82

### IMP-044 — migration-downgrade-safety

- Level: `L`; type: `data/schema`
- Owner: `pf-db`
- Affected: `pf-db`, `pf-base`
- Next action: Accepted with conditions 2026-12-29 (pf-db PR 61, pf-base PR 171-173, pf-improvements PR 253-255); not released. FU4 and FU1 done (pf-db PR 62); FU5c merged and deployed 2026-12-30 (revision Ready, traffic split not read; pf-svc-user PR 42, before FU5a, FU5b, FU5d by owner decision); FU5a readings recorded 2026-12-30 (owner's, not agent-verified; D2 live value verified, concurrency 10); FU5b FINAL 2026-12-30 (budget 100 with margin 10, D1 deferred; autoscaling 0.25 to 2 CU, pooler yes, no low role limits, owner's readings); FU5d done 2026-12-30 (pf-db PR 63, squash 4c930e0); open: FU2 (template merged 2026-12-30, pf-svc-income PR 68; the owner fills the content or defers), FU3 (probe 17(a): waiting for the owner's results), the Neon suspend-timeout reading (not blocking), the pf-svc-income role question (open, outside IMP-044), an optional pf-db docs follow-up, the owner's decision on whether pf-agt-finance-reviewer.md needs a case for a registry entry that exists but is unfilled, a repeat log read after real traffic and behaviour under load (post-deploy health read 2026-12-30: no 5xx or crash seen in a short, low-traffic window; budget still covers two services while the early merge leaves pf-svc-user at pool_size=5 and max_overflow=0; the owner's first authenticated call 2026-12-30 observed: 200, 23.25 s first call, 1.22 s repeat, slow first call a hypothesis of a connection wait after idle, not verified; not acceptance); then the owner records the release decision. The domain-triggers.md follow-up is DONE 2026-12-30 (pf-base PR 174, merge e94ed2a; superseded wording: prepared, not yet published).
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-044-migration-downgrade-safety/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/83

### IMP-045 — pf-sheets-workload-authentication

- Level: `L`; type: `security`
- Owner: `pf-sheets`
- Affected: `pf-sheets`, `pf-postman`
- Next action: Wait for the IMP-029 design, then adopt its principal and scope for the export operation and implement the workload credential flow in pf-sheets.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-045-pf-sheets-workload-authentication/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/85

### IMP-046 — global-reference-write-authorization

- Level: `L`; type: `security`
- Owner: `pf-svc-reference`
- Affected: `pf-svc-gateway-proxy`, `pf-svc-reference`, `pf-postman`
- Next action: Re-verify the unprotected write routes, then apply the IMP-029 principal and write scope in the proxy and in pf-svc-reference.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-046-global-reference-write-authorization/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/86

### IMP-047 — ci-pipeline-stage-separation

- Level: `L`; type: `tooling`
- Owner: `pf-svc-common`
- Affected: `pf-svc-common`, `pf-svc-user`, `pf-svc-income`, `pf-svc-reference`, `pf-db`, `pf-sheets`, `pf-postman`, `pf-improvements`
- Next action: Refresh the workflow investigation matrix after IMP-025, IMP-036, and IMP-044, then start with pf-svc-common (uv.lock install, actionlint, remove test on push).
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-047-ci-pipeline-stage-separation/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/88

### IMP-048 — proxy-scanned-image-deploy

- Level: `L`; type: `security`
- Owner: `pf-svc-gateway-proxy`
- Affected: `pf-svc-gateway-proxy`
- Next action: Verify the live deployer roles, registry, and environment rules, then add the main branch guard.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-048-proxy-scanned-image-deploy/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/89

### IMP-049 — migration-deploy-ordering

- Level: `L`; type: `reliability`
- Owner: `pf-db`
- Affected: `pf-db`, `pf-svc-common`
- Next action: Re-verify how migrations and service deploys trigger on one merge, then write the recommendation.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-049-migration-deploy-ordering/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/90

### IMP-050 — image-reproducibility

- Level: `L`; type: `reliability`
- Owner: `pf-svc-common`
- Affected: `pf-svc-common`, `pf-svc-gateway-proxy`, `pf-svc-reference`, `pf-svc-income`, `pf-svc-user`
- Next action: Verify how each service Dockerfile installs dependencies and which Python it uses.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-050-image-reproducibility/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/91

### IMP-052 — contribution-cap-seed-correction

- Level: `L`; type: `data/schema`
- Owner: `pf-db`
- Affected: `pf-db`, `pf-svc-income`, `pf-svc-reference`
- Next action: Owner confirms the official cap values per year and whether stored periods before 2024 exist; then write the recommendation.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-052-contribution-cap-seed-correction/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/113

### IMP-053 — cloud-read-agent

- Level: `L`; type: `security`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`, `pf-db`
- Next action: Closed 2026-12-18: both slices accepted by the owner. Follow-up: IMP-055 restarts its intake once IMP-054 is released.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-053-cloud-read-agent/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/114

### IMP-054 — git-operations-agent

- Level: `L`; type: `security`
- Owner: `pf-base`
- Affected: `pf-base`
- Next action: Approved 2026-12-19. Slice 3: the pf-base pull request (role and docs by pf-coder; guard files and tests applied by the owner or the main session after the owner opens the guard), then the live probes of slice 4. Open first: the agent name, the probe repository, the permission mode for publishing, and the owner's settings.local.json cleanup.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-054-git-operations-agent/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/115

### IMP-055 — cloud-operator-agent

- Level: `L`; type: `security`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`
- Next action: Slice 1a is closed with owner waivers (2026-12-21); the probe job deletion and alias removal are done (owner-reported); the docs checklist remains.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-055-cloud-operator-agent/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/116

### IMP-056 — ecosystem-billing-report

- Level: `L`; type: `cost`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`, `pf-ops-billing`, `pf-svc-gateway-proxy`, `pf-svc-common`, `pf-postman`, `gcp-scheduler-runner`
- Next action: Released and accepted 2026-12-18. Only criterion 11 remains: record the 7-day cost (2026-12-18 to 2026-12-24) from 2026-12-25, then close.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-056-ecosystem-billing-report/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/117

### IMP-057 — gcp-auth-no-silent-fallback

- Level: `L`; type: `security`
- Owner: `pf-svc-common`
- Affected: `pf-svc-common`, `pf-ops-billing`, `pf-svc-user`, `pf-svc-reference`, `pf-svc-income`, `pf-improvements`
- Next action: Registered 2026-12-18. Owner read-only checks of the key inventory (organization secrets, last use of the two user-managed keys); disable the keys if unused. The code change waits for the IMP-025 first slice.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-057-gcp-auth-no-silent-fallback/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/121

### IMP-058 — pf-git-issue-operations

- Level: `L`; type: `security`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`
- Next action: Brief approved 2026-12-20; slice 1 code and docs delivered in a pf-base pull request. After merge and a session restart: the permission_mode probe and the live probes on one probe issue (owner), then close-out.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-058-pf-git-issue-operations/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/130

### IMP-059 — code-puppy-enforcement

- Level: `L`; type: `security`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`
- Next action: Released 2026-12-25 (pf-base PR 168, pf-improvements PR 239). The owner sets the Project Status; optional follow-up: delete the user-level orchestrator shim.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-059-code-puppy-enforcement/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/134

### IMP-060 — orchestrator-project-management

- Level: `L`; type: `process`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`
- Next action: Approved 2026-12-20 for the reduced cut (checkpoint, follow-up, reminder proposals, scope-change control, release checklist, one-line retrospective). Waits for IMP-055 slice 1a; the owner sets the Project Queue rank (directly after IMP-055, before IMP-059). Not in parallel with IMP-055, IMP-058 or IMP-059.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-060-orchestrator-project-management/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/138

### IMP-061 — agent-naming

- Level: `L`; type: `process`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`, `pf-svc-gateway-proxy`, `pf-db`
- Next action: Released 2026-12-22: both phases merged (pf-base #144, #145, #146; docs pull requests in pf-improvements, pf-svc-gateway-proxy and pf-db) and accepted by the owner. Follow-ups: IMP-059 carries the .wibey/agents set check; the owner sets the Project Status to Released.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-061-agent-naming/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/139

### IMP-062 — pf-git-project-status

- Level: `L`; type: `security`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`
- Next action: Released 2026-12-22 by the owner's order: pf-base #148 merged, live probe on Issue 139 done, hook suite green. Both acceptance gates ACCEPT WITH CONDITIONS; reverted-tree suite 1341 passed. Open for the owner: publish hardening-status item 12, the Issue 147 body, and the Project Status.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-062-pf-git-project-status/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/147

### IMP-063 — security-audit-skill-adoption

- Level: `L`; type: `security`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`, `pf-svc-gateway-proxy`, `pf-svc-user`
- Next action: Registered 2026-12-22; brief approved 2026-12-22. Waits for the owner's two reserved decisions, then slice 1.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-063-security-audit-skill-adoption/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/150

### IMP-064 — security-evidence-scripts

- Level: `M`; type: `security`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`
- Next action: Registered 2026-12-22; Issue #151. Starts after IMP-063 slice 1 merges; never in parallel with IMP-059.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-064-security-evidence-scripts/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/151

### IMP-065 — pf-git-project-intake

- Level: `L`; type: `security`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`
- Next action: Registered 2026-12-22; Issue #152. Implemented and live-probed 2026-12-24 (pf-base PR 160); closure recorded 2026-12-24, see the Project for Status. Criterion 13 left an accepted limit; follow-up IMP-070 (Issue #162).
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-065-pf-git-project-intake/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/152

### IMP-066 — brief-rigor-gates

- Level: `M`; type: `process`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`
- Next action: Registered 2026-12-22; Issue #153. Brief approved 2026-12-22 after both gates. Never in parallel with IMP-059, IMP-060 follow-ups or IMP-063 slice 1 on the same role files.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-066-brief-rigor-gates/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/153

### IMP-067 — session-map-and-handoff

- Level: `M`; type: `process`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`
- Next action: Registered 2026-12-22; Issue #154. Brief approved 2026-12-22 after both gates. Measure first; never in parallel with IMP-059 on AGENTS.md or role files.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-067-session-map-and-handoff/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/154

### IMP-068 — verification-runbooks

- Level: `M`; type: `process`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`
- Next action: Registered 2026-12-23; Issue #155. Both gates passed and the owner approved the brief 2026-12-23. Bounded investigation first; no skill, hook or guard change; never in parallel with IMP-066 on role files.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-068-verification-runbooks/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/155

### IMP-069 — requirements-files-evidence

- Level: `M`; type: `security`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`
- Next action: Registered 2026-12-23; Issue #159; Project Queue rank 42, Planned, Priority Low. Deferred and trigger-gated: starts only when IMP-050 decides how images install dependencies or a module adopts requirements*.txt; closes unreleased if IMP-050 settles on a tracked uv.lock.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-069-requirements-files-evidence/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/159

### IMP-070 — guard-item-add-issue-only

- Level: `L`; type: `security`
- Owner: `pf-base`
- Affected: `pf-base`, `pf-improvements`
- Next action: Registered 2026-12-24; Issue #162; follow-up of IMP-065 criterion 13. Draft; intake gates pending; in Project 1 at Queue rank 43 (2026-12-24), Status Planned. Until it ships the main session confirms the item-add target is an Issue before briefing pf-agt-git.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-070-guard-item-add-issue-only/brief.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/162

### IMP-071 — reference-ci-skip-guard

- Level: `S`; type: `testing`
- Owner: `pf-base`
- Affected: `pf-svc-reference`, `pf-improvements`
- Next action: Registered 2026-12-24; Issue #167. Both gates passed and the owner approved the brief 2026-12-24; Project Queue rank 22 since 2026-12-30 (was 20 before IMP-072 was ranked, then 21), directly before IMP-047. Next: evidence setup, then the conftest change in pf-svc-reference.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-071-reference-ci-skip-guard/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/167

### IMP-072 — payroll-rounding-and-tolerances

- Level: `L`; type: `reliability`
- Owner: `pf-svc-income`
- Affected: `pf-svc-income`, `pf-improvements`
- Next action: Registered 2026-12-30; Issue #188. Intake review done 2026-12-30; brief approval and gate verdicts recorded 2026-12-30; Project Queue rank 20 since 2026-12-30 (19 until IMP-074 took 18). Next: pf-agt-planner writes the recommendation.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-072-payroll-rounding-and-tolerances/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/188

### IMP-073 — payroll-runtime-role-finding

- Level: `S`; type: `security`
- Owner: `pf-svc-income`
- Affected: `pf-svc-income`, `pf-db`, `pf-improvements`
- Next action: Registered 2026-12-31; Issue #185. Intake reviews approved with conditions 2026-12-31, conditions applied; brief approval and verdicts recorded 2026-12-31. Open step: the owner destroys version 1 of the pf-svc-income database secret (owner-only, reminder 2027-01-06); Released only after the owner reports the date. Queue rank 22 (already set; tie with IMP-071 accepted 2026-12-31). Next: after the registration pull request merges, the owner orders the Issue 185 title edit and comment; the owner sets the Project fields; the destroy step stays the owner's.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-073-payroll-runtime-role-finding/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/185

### IMP-074 — issue-imp-one-to-one

- Level: `M`; type: `process`
- Owner: `pf-base`
- Affected: `pf-improvements`
- Next action: Registered 2026-12-30; Issue #189. Intake review done 2026-12-30; brief approval and gate verdicts recorded 2026-12-30. Queue rank 18 set in Project 1 on 2026-12-30, directly after IMP-044. Next: pf-agt-planner writes the recommendation.
- Plan: https://github.com/mrturo-pf/pf-improvements/blob/main/records/IMP-074-issue-imp-one-to-one/plan.md
- Issue: https://github.com/mrturo-pf/pf-base/issues/189
