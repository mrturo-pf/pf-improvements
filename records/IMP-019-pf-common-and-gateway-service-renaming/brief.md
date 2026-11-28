# Brief: shared repository service-name normalization

Date: 2026-11-27  
Status: in progress  
Level: L  
Scope: repository identities, workspace paths, shared tooling references, gateway runtime/package identity, Cloud Run, IAM, Workload Identity Federation, API Gateway backends, secrets, deployment workflows, and architecture metadata.
Related artifacts: investigation.md · recommendation.md · plan.md

## Objective

Rename the remaining PF repositories that do not use the active `pf-svc-*` service
identity convention:

| Current repository | Proposed repository |
|---|---|
| `pf-common` | `pf-svc-common` |
| `pf-gateway-proxy` | `pf-svc-gateway-proxy` |

The change must update GitHub repository names, local checkout paths, remotes, workspace
metadata, ecosystem documentation, architecture sources, generated architecture artifacts,
Python package identity, Cloud Run service identity, service accounts, Workload Identity
Federation, API Gateway backend addresses, deployment workflows, and operational secrets.
The public HTTP routes and request/response contract must remain unchanged.

The desired Cloud Run backend identity is:

```text
https://pf-svc-<generated-suffix>.us-central1.run.app
```

The suffix is provider-generated and must be captured from the deployed service rather than
invented or hard-coded.

## Acceptance criteria

1. Both GitHub repositories are renamed or their canonical replacement repositories are
   established with redirect behavior documented.
2. Local checkouts use `modules/pf-svc-common` and `modules/pf-svc-gateway-proxy`.
3. All active repository references, links, remotes, workspace indexes and architecture
   sources use the proposed names.
4. Historical records retain old names where they describe historical state, but every
   retained occurrence is classified in evidence.
5. The gateway runtime identity is fully migrated: Python distribution/module, Cloud Run
   service, service accounts, Workload Identity Federation, API Gateway backend addresses,
   deployment workflow, and operational documentation use the new identity. Public routes
   remain unchanged.
6. All affected repository checks and architecture validation pass.
7. No secrets, credentials, production payloads or historical evidence are introduced or
   rewritten silently.

## Non-objectives

- No database schema or table rename.
- No API route or public path rename.
- No database schema or table rename.
- No blind replacement inside historical improvement records.
- No direct production deployment before the documented rollout gates pass.
- No deletion of the old Cloud Run service until cutover, rollback and an observation
  window are complete.
