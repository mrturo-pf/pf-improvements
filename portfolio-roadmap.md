# PF improvement dependency roadmap

Date: 2026-12-04

This document records the technical dependency rationale for the platform improvements. The
GitHub Project remains authoritative for operational status, priority, queue rank, owners, and
live blockers. This roadmap does not replace Issues or Project fields.

## Required order

```text
IMP-022 multi-user workspaces
    -> IMP-030 scheduler workload authentication

IMP-023 pf-cloud-infra
    -> IMP-024 github-repository-governance
        -> IMP-026 cicd-supply-chain-security
            -> IMP-025 release-environment-promotion
                -> IMP-028 policy-as-code
                    -> IMP-029 disaster-recovery-restore-drills

IMP-027 service-catalog-ownership starts after the IMP-023/024 inventories and feeds all
subsequent work; it is a parallel metadata track, not a production prerequisite for release.

Existing capabilities remain dependencies:
- IMP-002 database backup/credential hardening -> IMP-029
- IMP-007 observability -> IMP-025 and IMP-029
- IMP-011 API/Postman contract coverage -> IMP-025
- IMP-021 resource lifecycle audit -> IMP-023 and IMP-029
- IMP-003/005 identity hardening -> IMP-023/024/026
```

## Rationale

1. `IMP-023` must establish the infrastructure inventory, state, environments, and identity boundaries.
2. `IMP-024` must establish repository governance before central workflows or settings are propagated.
3. `IMP-026` must secure the build and workflow supply chain before artifacts are trusted for promotion.
4. `IMP-025` can then coordinate immutable releases and compatibility gates.
5. `IMP-028` should turn the proven rules into blocking policy gates instead of guessing at policy first.
6. `IMP-029` exercises the resulting infrastructure and release model through recovery drills.
7. `IMP-027` runs as the catalog track after the initial inventories and supplies ownership metadata to every track.
8. `IMP-030` follows `IMP-022` because the workload-authentication contract depends on the completed user/workload boundary and must not be solved by impersonating a user.

## Existing improvements intentionally extended instead of duplicated

- Observability and SLO work belongs in `IMP-007`; `IMP-025` and `IMP-029` consume its evidence.
- API contract and Postman coverage belongs in `IMP-011`; `IMP-025` consumes its contract gate.
- Resource lifecycle and cost controls belong in `IMP-021` and `IMP-023`; new cost governance is not created as a duplicate task.
- Database credential and backup controls remain in `IMP-002`, `IMP-003`, and `IMP-005`; `IMP-026` and `IMP-029` consume those boundaries.

No task may promote production merely because its predecessor passed CI. Each task still requires
its own Issue, approval, evidence, and repository-specific rollout gates.
