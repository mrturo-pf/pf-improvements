# PF improvement dependency roadmap

Date: 2026-12-04

This document records the technical dependency rationale for the platform improvements. The
GitHub Project remains authoritative for operational status, priority, queue rank, owners, and
live blockers. This roadmap does not replace Issues or Project fields.

## Required order

```text
IMP-021 multi-user workspaces
    -> IMP-029 scheduler workload authentication

IMP-022 pf-cloud-infra
    -> IMP-023 github-repository-governance
        -> IMP-025 cicd-supply-chain-security
            -> IMP-024 release-environment-promotion
                -> IMP-027 policy-as-code
                    -> IMP-028 disaster-recovery-restore-drills

IMP-026 service-catalog-ownership starts after the IMP-022/024 inventories and feeds all
subsequent work; it is a parallel metadata track, not a production prerequisite for release.

Existing capabilities remain dependencies:
- IMP-002 database backup/credential hardening -> IMP-028
- IMP-007 observability -> IMP-024 and IMP-028
- IMP-011 API/Postman contract coverage -> IMP-024
- IMP-020 resource lifecycle audit -> IMP-022 and IMP-028
- IMP-003/005 identity hardening -> IMP-022/024/026
```

## Rationale

1. `IMP-022` must establish the infrastructure inventory, state, environments, and identity boundaries.
2. `IMP-023` must establish repository governance before central workflows or settings are propagated.
3. `IMP-025` must secure the build and workflow supply chain before artifacts are trusted for promotion.
4. `IMP-024` can then coordinate immutable releases and compatibility gates.
5. `IMP-027` should turn the proven rules into blocking policy gates instead of guessing at policy first.
6. `IMP-028` exercises the resulting infrastructure and release model through recovery drills.
7. `IMP-026` runs as the catalog track after the initial inventories and supplies ownership metadata to every track.
8. `IMP-029` follows `IMP-021` because the workload-authentication contract depends on the completed user/workload boundary and must not be solved by impersonating a user.

## Existing improvements intentionally extended instead of duplicated

- Observability and SLO work belongs in `IMP-007`; `IMP-024` and `IMP-028` consume its evidence.
- API contract and Postman coverage belongs in `IMP-011`; `IMP-024` consumes its contract gate.
- Resource lifecycle and cost controls belong in `IMP-020` and `IMP-022`; new cost governance is not created as a duplicate task.
- Database credential and backup controls remain in `IMP-002`, `IMP-003`, and `IMP-005`; `IMP-025` and `IMP-028` consume those boundaries.

No task may promote production merely because its predecessor passed CI. Each task still requires
its own Issue, approval, evidence, and repository-specific rollout gates.
