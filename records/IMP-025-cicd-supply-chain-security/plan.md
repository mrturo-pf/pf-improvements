# Plan: CI/CD supply-chain security

Date: 2026-12-04  
Status: implementation pending; design and authorization required  
Level: L

- [ ] Open the coordination Issue and add it to the PF Ecosystem Improvements Project.
- [ ] Perform a read-only inventory and classify existing state, owners, dependencies, and exceptions.
- [ ] Define schemas, profiles, validation rules, least-privilege identities, and secret boundaries.
- [ ] Implement and test a non-production dry run, controlled change, failure path, and rollback.
- [ ] Add drift detection, audit evidence, and explicit production approval.
- [ ] Integrate with affected repositories without moving their owned code or runtime behavior.
- [ ] First slice (owner decision 2026-12-12): also pin the `pf-svc-common` checkout inside `deploy-reusable.yml` to the caller's SHA (a `common_ref` input if GitHub exposes no context for it), so changes to `.github/actions/*` no longer reach the services without a consumer PR. `IMP-047` depends on this.
- [ ] Publish sanitized evidence and update the coordination Issue.

## Dependencies

- IMP-023 reusable workflow governance
- IMP-022 keyless cloud deployment
- IMP-024 trusted artifact promotion

## Required delivery order

1. Complete IMP-022 inventory and infrastructure foundations.
2. Complete IMP-023 repository governance and reusable workflow controls.
3. Complete IMP-025 supply-chain controls before trusting centrally promoted artifacts.
4. Implement this improvement in non-production.
5. Integrate IMP-027 policy checks and IMP-024 release gates.
6. Validate existing IMP-007 observability and IMP-011 contract coverage.
7. Promote to production only after reviewed plans, explicit approval, and rollback evidence.

## Change log

- 2026-12-18: the `IMP-056` and intake reviews confirmed the checkout gap and widened the first slice: pin the `pf-svc-common` checkouts in `deploy-reusable.yml` (deploy, smoke-test, scan and docs jobs), the consumers' `docs-check-reusable.yml@main` references, and the unpinned `pf-svc-common` checkouts in `pf-db`'s own workflows. It is the prerequisite of the `IMP-057` rollout.
