# PF improvement dependency roadmap

Date: 2026-12-04  
Execution order revised 2026-12-12 (previous order approved 2026-12-11)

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

Revised 2026-12-12 after a portfolio review by `pf-product-owner` and `pf-tech-lead`. The
rules are: urgent first (production failing, privacy, data loss), then the simplest work,
grouping tasks that touch the same repository. The dependency chain above is never
reordered. `IMP-021` is released and `IMP-030` is released; neither is ranked. [OP] marks a
step that needs a manual operator action or live GCP evidence that the review could not
verify from the repositories.

| Order | ID | Repositories | Effort | Why here |
| --- | --- | --- | --- | --- |
| 0 | Verification [OP] | none (read-only) | 1 h | Confirm the last successful reference sync, whether the 2026-12 tax brackets and recent economic indices exist, the `pf-sheets` Apps Script logs, and the value of `PF_SVC_REFERENCE_BASE_URL`. |
| 1 | Interim manual sync [OP] | none | 1 h per run | The owner calls `POST /reference/sync` through the gateway with a bounded `lookback_days`, then the async export. Repeat monthly until `IMP-029` ships. Needs owner approval. |
| 2 | `IMP-042` | proxy | 2-4 h | Binds the proxy context cache to identity. Before `IMP-029`: both touch `_user_context`. Level L by rule (authentication control). |
| 3 | `IMP-044` | pf-db | 0.5-1 d | Guards on the 0026 and 0027 downgrades; reconcile `AGENTS.md` with the workflow. Latent data loss, cheap. Level L by rule (destructive operation). |
| 4 | `IMP-035` [OP] | IAM only | 1 h | Remove the legacy invoker from the proxy. |
| 5 | `IMP-031` part 1 | pf-svc-user | 1 d | Correlation middleware only; test the introspection path explicitly. Leave and 403 move to order 16. |
| 6 | `IMP-040` checklist | improvements | 2 h | Add the global reference-write gap, `IMP-042`, and `IMP-031` part 2 to the allowlist prerequisites. |
| 7 | `IMP-032` [OP] | pf-db, pf-svc-income, pf-postman | 1 d | Privacy. Export the real template to the ignored `secrets/` directory first. Queue behind `IMP-044` in pf-db. |
| 8 | `IMP-029` design | proxy, reference, runner, pf-sheets, common, postman | 1-2 d | One contract of principals and scopes for scheduler auth, `pf-sheets` auth, and the global reference-write gap. The current plan assumes a non-production environment that does not exist. |
| 9 | `IMP-029` implementation [OP] | proxy, then reference, then runner | 3-5 d | Proxy deny-by-default, then enforcement in reference, then the runner; enable in production with a rollback. Needs IAM changes. |
| 10 | `pf-sheets` authentication (new) | pf-sheets, pf-postman | 1-2 d | The macro sends only the retired `X-API-Key`. Shape depends on the order 8 decision (user path is valid only while the macro is manual). Update `docs/api.md`. |
| 11 | `IMP-036` first cut [OP] | pf-svc-user, proxy, IAM | 2-3 d | Application-level protection of `/me/deactivate` plus per-resource deployer roles. Narrowing invokers alone does not work: deployers hold project-level `run.admin` and need invoke for smoke tests. |
| 12 | `IMP-043` [OP] | pf-svc-common | 1-2 d | Apply and rollback procedure before any gateway configuration change. |
| 13 | `IMP-038` measurement [OP] | none | 0.5 d | Measure cold start only; change nothing, and never raise `min-instances` without a cost decision. |
| 14 | `IMP-037` and retired `X-API-Key` leftovers | pf-postman, pf-svc-common | 0.5-1 d | Hygiene. The route-map part waits for the `IMP-043` procedure. |
| 15 | Tracking closures | improvements | 0.5 d | `IMP-015`, `IMP-017`, `IMP-019`, `IMP-008` (CI evidence missing); `IMP-020` after 2026-12-30. |
| 16 | Pre-allowlist package | pf-svc-user, pf-db, pf-svc-income, proxy, reference | weeks | Only when the owner decides to invite someone: global reference-write gap (if not closed in order 9), `IMP-041`, `IMP-031` part 2, `IMP-034` (expand and contract), full `IMP-036`, `IMP-039`, then run the `IMP-040` gate. |
| 17 | Platform chain `IMP-022` to `IMP-028` | several | large | Deferred and re-scoped; costs and cheaper alternatives must be shown before any gate. Two cheap slices may move earlier: pin Actions by SHA with minimal permissions (`IMP-025`) and a database-only restore drill on a disposable Neon branch (`IMP-028`). |

Notes:

- Same repository, never in parallel. Proxy: `IMP-042`, `IMP-029`, `IMP-036`. pf-svc-user:
  `IMP-031` part 1, `IMP-036`, `IMP-041`, `IMP-031` part 2. pf-db: `IMP-044`, `IMP-032`,
  `IMP-034`. pf-postman: `IMP-032`, then `IMP-037`.
- Orders 2 to 5 touch different repositories and can run in parallel.
- `IMP-033` is deferred until a second environment is approved. It is a hidden prerequisite
  of any non-production environment (`IMP-029` staging, `IMP-039`, `IMP-022`).
- `IMP-026` may be merged into the `IMP-022` inventory or dropped; it is not a production
  prerequisite.
- The plan templates of `IMP-024`, `IMP-025`, `IMP-026`, `IMP-027`, and `IMP-028` have
  circular dependencies (`IMP-025` and `IMP-024` each require the other) and generic,
  non-observable acceptance criteria. Fix them when each task starts; they cannot pass a
  recommendation gate as written.
- The global reference-write gap: any `ACTIVE` user can call `POST /reference/*/refresh`
  with manual values. It does not matter with one user and blocks widening the allowlist.
- Open owner decisions: approve the interim sync and who runs it; the principal type for
  `pf-sheets`; whether the new items become separate improvements or merge into `IMP-029`;
  whether `IMP-042` and `IMP-044` are Level L; editing already applied downgrades; where
  the private template lives; the cheap `IMP-025` and `IMP-028` slices; when the first
  extra user is invited.
- The GitHub Project `Queue rank` must be updated by the owner to match this table.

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
