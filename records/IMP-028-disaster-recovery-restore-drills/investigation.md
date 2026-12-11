# Investigation: disaster recovery and restore drills

Date: 2026-12-04  
Status: proposed; implementation pending  
Level: L

PF currently manages prove recovery of database, terraform state, secret references, cloud run, scheduler, gateway, and release metadata. The capability is distributed across independent repositories and manual operational settings, which creates drift, unclear ownership, and unsafe cross-repository changes.

This improvement is intentionally separate from existing overlapping work. It preserves repository ownership boundaries, stores no secrets or production payloads, and uses reviewed automation rather than silent mutation. A read-only inventory must precede implementation.

## Affected scope

pf-db, pf-cloud-infra, pf-github-config, pf-svc-user, pf-svc-gateway-proxy, pf-svc-income, pf-svc-reference

## Key risks

- Existing settings or recovery procedures may be lost if automation is applied before import.
- Central automation can increase blast radius unless it is allowlist-based and least-privilege.
- Passing infrastructure checks does not prove application, data, contract, or authorization correctness.
