# PF improvement dependency roadmap

Date: 2026-12-04  
Execution order revised and approved: 2026-12-11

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

IMP-026 service-catalog-ownership consumes the IMP-022 inventory, the IMP-023 repository
catalog, and the IMP-024 release metadata, and supplies ownership data to IMP-027. It is a
metadata track, not a production prerequisite for release.

Existing capabilities remain dependencies:
- IMP-002 database backup/credential hardening -> IMP-028
- IMP-007 observability -> IMP-024 and IMP-028
- IMP-011 API/Postman contract coverage -> IMP-024
- IMP-020 resource lifecycle audit -> IMP-022 and IMP-028
- IMP-003/005 identity hardening -> IMP-022/024/026
```

## Proposed execution order

The order below applies two rules: finish the simplest work first, and group tasks that
touch the same service or repositories. The dependency chain above is never reordered.
`IMP-021` stays first because it is in progress. `IMP-030` is released and is not ranked.

| Order | ID | Task | Open plan items | Why here |
| --- | --- | --- | --- | --- |
| 1 | `IMP-021` | multi-user workspaces | 0 | In progress. Every plan check is complete or explicitly deferred and the owner accepted it on 2026-12-12; remaining: the closeout merge and the coordination closeout. Widening the allowlist waits for IMP-040. |
| 2 | `IMP-031` | user correlation and membership authorization | 23 | Level M, one repository (`pf-svc-user`). Same service as `IMP-021`, so do it while that context is fresh. Closes a gap against the shared `X-Request-ID` rule. |
| 3 | `IMP-032` | real employment data removal | 13 | Small and no cloud cost. Privacy cleanup in `pf-db`, `pf-svc-income`, and `pf-postman`. Needs one manual template load. |
| 4 | `IMP-033` | GCP project id externalization | 15 | Mechanical, no cloud cost. Batch it with `IMP-032`, which touches the same repositories. Prepares `IMP-022` and `IMP-024` for new environments. |
| 5 | `IMP-029` | scheduler workload authentication | 25 | Needs `IMP-021`. Cross-repository security fix, larger than 2 to 4, and it needs GCP IAM changes. It also fixes a failing scheduled sync. |
| 6 | `IMP-022` | pf-cloud-infra | 81 | Largest item. Foundation for the whole platform chain. |
| 7 | `IMP-023` | github-repository-governance | 51 | Needs the repository catalog before workflows are shared. |
| 8 | `IMP-025` | cicd-supply-chain-security | 7 | Secures build artifacts before they are trusted for promotion. |
| 9 | `IMP-024` | release-environment-promotion | 7 | Needs trusted artifacts from `IMP-025`. |
| 10 | `IMP-026` | service-catalog-ownership | 7 | Needs the `IMP-024` release metadata. A catalog is simpler than a policy engine and feeds it. |
| 11 | `IMP-027` | policy-as-code | 7 | Turns the proven rules, and the catalog ownership data, into blocking checks. |
| 12 | `IMP-028` | disaster-recovery-restore-drills | 7 | Last: it exercises the whole infrastructure and release model. |

Notes:

- Open plan item counts come from each `plan.md` on 2026-12-11. The plans for `IMP-024`,
  `IMP-025`, `IMP-026`, `IMP-027`, and `IMP-028` are short templates, so their real effort
  is larger than the count suggests.
- Orders 2 to 4 are independent of each other and of the platform chain. They can run in
  parallel with `IMP-021` if capacity allows.
- The `IMP-025` plan lists `IMP-024` as a dependency, while the `IMP-024` plan requires
  `IMP-025` first. This roadmap follows the `IMP-024` plan. Fix the `IMP-025` plan when
  that task starts.
- The GitHub Project `Queue rank` matches this table as of 2026-12-11.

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
