# Recommendation: rename shared PF repositories

Date: 2026-11-27  
Status: completed
Level: L  
Scope: repository identity and active ecosystem references.

## Recommendation

Implementation is complete. The GitHub repositories were renamed, local checkouts and
active references were migrated, and the runtime infrastructure cutover was completed
with the owner-authorized observation window skipped. Final operational evidence is
recorded in `investigation.md`.

Proceed with the already-completed repository rename, then execute a separate,
backward-compatible infrastructure migration for the gateway:

1. Keep `pf-svc-common` as the canonical shared tooling repository.
2. Keep `pf-svc-gateway-proxy` as the canonical gateway repository and Python package.
3. Provision `pf-svc` as the new Cloud Run service in parallel with
   `pf-gateway-proxy`. The repository and package remain `pf-svc-gateway-proxy`; the
   shorter Cloud Run name is required to produce the requested URL prefix.
4. Create the new service accounts and WIF bindings, retaining the old identities during
   the rollback window.
5. Deploy the gateway image and validate its health and routing behavior directly.
6. Update API Gateway/OpenAPI backend addresses and audiences to the actual new Cloud Run
   URL: `https://pf-svc-<generated-suffix>.us-central1.run.app`.
7. Grant API Gateway invoker access to the new service and deploy the new API Gateway
   configuration.
8. Run synthetic health, API-key, routing, header-propagation, timeout, and rollback
   validation.
9. Cut traffic over only after all checks pass; retain the old service until the approved
   observation window closes.
10. Remove old Cloud Run/IAM resources only in a separately approved cleanup step.

This sequence avoids treating a Cloud Run rename as an in-place metadata edit. Cloud Run
service names are immutable identities, so the safe operation is provision, validate,
cut over, observe, then retire.

## Rationale

The active service repositories use the `pf-svc-*` convention. The repository rename is
complete; the remaining inconsistency is the deployed gateway identity and URL. A staged
infrastructure migration limits risk while still delivering the requested end state:
repository, package, Cloud Run service, IAM identities, WIF, API Gateway backend and
operational documentation all use `pf-svc-gateway-proxy`, while HTTP routes and backend
contracts remain stable.

## Decision gates

Implementation must not begin until the owner confirms:

- the exact target names `pf-svc-common` and `pf-svc-gateway-proxy`;
- whether GitHub repository rename redirects are acceptable;
- whether the complete Cloud Run/IAM/API Gateway rename is approved;
- the consumer checkout migration window;
- the required PR/branch workflow in each repository.

## Rollback

Restore the previous local paths and `origin` URLs, and use GitHub rename redirects or
repository settings to restore the former canonical identity if the migration is stopped.
Do not roll back by rewriting Git history or deleting historical records.
