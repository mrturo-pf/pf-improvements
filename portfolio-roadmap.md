# PF improvement dependency roadmap

Date: 2026-12-04  
Execution order revised 2026-12-12 (previous order approved 2026-12-11); `IMP-053` and `IMP-054` added 2026-12-14; `IMP-056` added 2026-12-16; Project Queue rank reordered 2026-12-18 and 2026-12-22

This document records the technical dependency rationale for the platform improvements. The
GitHub Project remains authoritative for operational status, priority, queue rank, owners, and
live blockers. This roadmap does not replace Issues or Project fields: its execution order is a
proposal with reasons, and when it differs from the Project `Queue rank`, the Project wins and
both are updated together.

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

Revised 2026-12-12 after a portfolio review by product review and technical review. The
rules are: urgent first (production failing, privacy, data loss), then the simplest work,
grouping tasks that touch the same repository. The dependency chain above is never
reordered. `IMP-021` is released and `IMP-030` is released; neither is ranked. [OP] marks a
step that needs a manual operator action or live GCP evidence that the review could not
verify from the repositories.

| Order | ID | Repositories | Effort | Why here |
| --- | --- | --- | --- | --- |
| 0 | Verification [OP] | none (read-only) | 1 h | Confirm the last successful reference sync, whether the 2026-12 tax brackets and recent economic indices exist, the `pf-sheets` Apps Script logs, and the value of `PF_SVC_REFERENCE_BASE_URL`. |
| 1 | `IMP-029` design (Phase A, contract) | proxy, reference, runner (external), postman, pf-base | 1-2 d | Owner priority: first in the queue. One contract of principals and scopes for scheduler authentication, `pf-sheets` workload authentication, and the global reference-write gap. No code, so `IMP-042` can run alongside. The current plan assumes a non-production environment that does not exist. |
| 2 | `IMP-042` | proxy | 2-4 h | Binds the proxy context cache to identity. Runs in parallel with the `IMP-029` design and must be merged before the `IMP-029` implementation touches `_user_context`. Level L with a minimal plan. |
| 2b | `IMP-052` contribution cap seed correction [OP] | pf-db (pf-svc-income and pf-svc-reference tests only if affected) | 0.5-1 d | Correctness (first value): production applies one 2018 cap to every period because the base seed holds only the two 2018 rows, its `DELETE` removes any others, and the dated rows are never loaded. Blocked by the owner's confirmed official values. Touches only `pf-db`, so it runs alongside orders 1 and 2 and goes before `IMP-044`, the next item in that lane. `IMP-051` records the caps after it. Level L. |
| 3 | `IMP-029` implementation [OP] | proxy, then reference, then runner | 3-5 d | Proxy deny-by-default, then enforcement in reference, then the runner; enable in production with a rollback. Needs IAM changes. No interim manual sync: the owner chose to fix the cause first. **Released 2026-12-14** (both gates ACCEPT WITH CONDITIONS, approved by the owner; follow-ups in the plan). |
| 3a | `IMP-056` ecosystem billing report [OP] | new `pf-ops-billing`; pf-svc-gateway-proxy, pf-svc-common, pf-postman, pf-base, pf-improvements; gcp-scheduler-runner (external) | about 4-6 d (inferred by the product review) plus owner operator steps | Owner order of 2026-12-16: Queue rank 2, directly behind `IMP-043`, which the owner moved to rank 1 the same day. A daily cloud-cost email with threshold alerts, after a Cloud Run Job run every minute was found by hand to be 85% of the month's cost. The owner chose a backend behind the gateway over the architect's Job alternative. It amends the `IMP-029` contract (a workload-only route and a second workload service) and so never runs in parallel with `IMP-046` on the proxy. Steps that change the `pf-svc-common` route map or deploy workflow wait for `IMP-043`; the rest can start at once. Runtime reporting, not cost governance: `IMP-020` and `IMP-022` keep that scope. Level L. |
| 3b | `IMP-053` cloud read-only agent [OP] | pf-base, pf-improvements; pf-db for slice 2 | 1-2 d per slice | Owner order of 2026-12-14: right after `IMP-029` closes. It removes the owner as courier of Cloud Shell results and re-checks the `IMP-029` scheduler evidence. Slice 1 (GCP) is pf-base and IAM only; slice 2 (Neon) is pf-db, after `IMP-052` and never in parallel with `IMP-044`. `IMP-045` and every row below it move down by five positions in the owner's sequence (for `IMP-056`, `IMP-053`, `IMP-054`, `IMP-043`, and `IMP-055`); the table numbering is unchanged. Level L. |
| 3c | `IMP-054` git operations agent | pf-base | 0.5-1 d | Owner order of 2026-12-14: immediately after `IMP-053`, ahead of `IMP-045`. Moves git writes and `gh pr create` from `pf-coder` to a dedicated agent. Same pf-base files as `IMP-053`, so it never runs in parallel with it. Level L. |
| 3c2 | `IMP-058` pf-git issue operations | pf-base, pf-improvements | about 1-2 d (inferred) | Registered 2026-12-19 after an intake review: right after `IMP-054` (it extends the `pf-git` agent and its guard, and waits for the `IMP-054` acceptance, slice 5), before `IMP-055`. It never runs in parallel with `IMP-055` slice 1a (same hook and adapter files). Displaces: `IMP-055` and every later item move down by one place. The Project `Queue rank` is set by the owner. Level L, security. |
| 3d | `IMP-043` gateway config drift check [OP] | pf-svc-common | 1-2 d | Owner order of 2026-12-16: Queue rank 1, ahead of `IMP-056` (its route-map step needs the apply procedure). Owner order of 2026-12-15: before `IMP-055`, so the API Gateway class of the cloud operator agent can ship with the apply and rollback procedure and the read-only drift check it reuses. **Released 2026-12-16** (`pf-svc-common` PR 82; both acceptance gates ACCEPT WITH CONDITIONS, approved by the owner; the write-side flags, quota and cost move to the first apply, `IMP-056` step 7; follow-ups in the plan). The proxy is out of scope. Works in a different repository from `IMP-053`, `IMP-054`, and `IMP-055`, so it may start earlier; `IMP-055` waits for it to be released. Level M. |
| 3e | `IMP-055` cloud operator agent, slice 1a [OP] | pf-base, pf-improvements; IAM outside the repositories | about 4-5.5 d plus about 5 h of owner work (inferred; the owner decides the cap) | Owner order of 2026-12-15: after `IMP-043`, ahead of `IMP-045` (product had proposed after `IMP-050` and that `IMP-045` must not slip; the owner decided otherwise). Scheduler pause, resume, and `RunJob` only (cut 2026-12-20: the API Gateway class is a separate slice with its own intake, after `IMP-043` has a procedure). Starts only after `IMP-053` is accepted and `IMP-054` is released, and the owner records the residual-risk re-acceptance in writing. 1b (Cloud Run deploys) is unranked and needs its own intake. IAM policy, IAM objects and keys, and Secret Manager are out. Slice 1a closed with owner waivers on 2026-12-21 (criterion 10, the live verification and the 30-day acceptance were waived, not met). Level L. |
| 3f | `IMP-060` orchestrator project-management duties | pf-base, pf-improvements | about 0.5-1 d (inferred) | Owner order of 2026-12-20, approved after the intake gates: directly after `IMP-055`, before `IMP-059`. Adds the duties no role owns that the orchestrator can fulfil from what it can read (checkpoint, follow-up tracking, reminder proposals, scope-change control, release checklist, retrospective owner and trigger) as drafts the owner records; no new agent, tool or state register. Same role file, adapters and `sync-agents.py` as `IMP-055`, `IMP-058` and `IMP-059`, so never in parallel with them. Level L. Approved 2026-12-20 for the reduced cut; effort about 0.5-1 d. |
| 3g | `IMP-061` agent naming (`pf-agt-*`) | pf-base, pf-improvements, pf-svc-gateway-proxy, pf-db | about 1-2 d in two phases (inferred) | Registered 2026-12-21 after the intake gates (product and technical: approved with conditions; Level L). Owner order: directly after `IMP-060`, before `IMP-059`. Renames the 13 agents (phase 1 prefix only for seven; phase 2 new names for six), including the Code Puppy adapters and configuration; phase 1 ships alone. Same role files, adapters and `sync-agents.py` as `IMP-055`, `IMP-058`, `IMP-059` and `IMP-060`, so never in parallel with them. |
| 3g2 | `IMP-062` `pf-agt-git` sets the Project Status of one item | pf-base, pf-improvements | about 0.5-1 d (inferred) | Registered 2026-12-22 after the intake gates (product and technical: approved with conditions; Level L, security). Owner order: before `IMP-059`. One fixed `gh project item-edit` form for `pf-agt-git` (no read form; the main session reads the item back), by-name form, no node ids (Amendment 1 superseded the ids-as-constants design), all current Status options, both modes with `ask`. Same role files, hook and `sync-agents.py` as `IMP-059`, so never in parallel with it. Displaces `IMP-059` and every later item by one place. **Released 2026-12-22** (`pf-base` #148; both acceptance gates ACCEPT WITH CONDITIONS). |
| 3g3 | `IMP-063` Adopt the practices of the `security-audit` skill | pf-base, pf-improvements, pf-svc-gateway-proxy, pf-svc-user | about 1-2 h owner review for slice 1, about 1 h per threat model (inferred) | Registered 2026-12-22 (product and tech review lines: approved with conditions; Level L, security); the brief awaits the owner's approval. Owner order: before `IMP-059`; never in parallel with it. Proposed Project `Queue rank` 9; `IMP-059` and every later item move down by one. Slice 1: reviewer role and a short attack-class checklist in `pf-base`; slice 2: `THREAT-MODEL.md` for the proxy and `pf-svc-user`. No cloud cost. |
| 3g4 | `IMP-064` Deterministic security evidence scripts | pf-base, pf-improvements | about 2 h owner review (inferred) | Registered 2026-12-22 (Level M, security); Issue pending. Two stdlib-only PF-written scripts in `pf-base` `scripts/quality/` (secret detector that redacts values; lockfile, pin and install-script checker), read-only, JSON output, tests. Directly after `IMP-063` (depends on its slice 1 merged); never in parallel with `IMP-059`. No cloud cost. A required CI check is a separate intake. `IMP-059` and later items shift down again in the Project rank, which the Project owns. |
| 4 | `IMP-045` `pf-sheets` workload authentication | pf-sheets, pf-postman | 1-2 d | The macro sends only the retired `X-API-Key`. Owner decision: it authenticates as a workload. Needs the `IMP-029` principal and scope; update `docs/api.md`. |
| 5 | `IMP-046` global reference-write authorization | proxy, reference | 1-2 d | Any `ACTIVE` user can call `POST /reference/*/refresh` with manual values. Designed with `IMP-029` (same authorization point), implemented after it. Blocks widening the allowlist. |
| 6 | `IMP-044` | pf-db | 0.5-1 d | Guards on the 0026 and 0027 downgrades (editing the applied downgrades is accepted); reconcile `AGENTS.md` with the workflow. Level L with a minimal plan. |
| 7 | `IMP-035` [OP] | IAM only | 1 h | Remove the legacy invoker from the proxy. |
| 8 | `IMP-031` part 1 | pf-svc-user | 1 d | Correlation middleware only; test the introspection path explicitly. Leave and 403 move to order 22. |
| 9 | `IMP-040` checklist | improvements | 2 h | Add the global reference-write gap, `IMP-042`, and `IMP-031` part 2 to the allowlist prerequisites. The checklist document is written early and is separate from the `IMP-040` gate item, whose rank follows its blockers. |
| 10 | `IMP-032` [OP] | pf-db, pf-svc-income, pf-postman | 1 d | Privacy. Store the real template in the ignored `secrets/` directory; do not rewrite history unless it contains personal data. Queue behind `IMP-044` in pf-db. |
| 11 | `IMP-036` first cut [OP] | pf-svc-user, proxy, IAM | 2-3 d | Application-level protection of `/me/deactivate` plus per-resource deployer roles. Narrowing invokers alone does not work: deployers hold project-level `run.admin` and need invoke for smoke tests. |
| 13 | `IMP-025` first slice | pf-svc-common, service repositories | 1-2 d | Owner decision: moved up. Pin GitHub Actions by commit SHA, set minimal workflow `permissions`, and pin the `pf-svc-common` checkout inside `deploy-reusable.yml` to the caller's SHA (owner decision 2026-12-12; `IMP-047` depends on it). Cheap, and it reduces the attack vector behind `IMP-036`. The rest of `IMP-025` stays deferred. |
| 14 | `IMP-028` first slice [OP] | none (Neon) | 0.5-1 d | Owner decision: moved up. Restore a Neon backup into a disposable branch and verify the data; database only. Depends only on `IMP-002`. The rest of `IMP-028` stays deferred. |
| 15 | `IMP-048` proxy scanned-image deploy [OP] | pf-svc-gateway-proxy | 1-2 d | Security: the proxy deploys an image nobody scanned, and a manual dispatch has no branch guard. Build and scan in GitHub, push to a proxy Artifact Registry, deploy by digest; about $0 if it fits the free tier (not verified). Needs the `IMP-036` first cut and the `IMP-025` first slice first. |
| 16 | `IMP-049` migration and deploy ordering | pf-db, pf-svc-common | not estimated | Correctness: a migration must be applied before a service that needs it receives traffic; decide a protected environment for `migrate`. Needs its own recommendation. In the pf-db queue after `IMP-044` and `IMP-032`, and before `IMP-047` (its pf-db slice needs it; reordered 2026-12-22). |
| 17 | `IMP-037` and retired `X-API-Key` leftovers | pf-postman, pf-svc-common | 0.5-1 d | Hygiene. The route-map part waits for the `IMP-043` procedure. Goes before `IMP-047`, whose `pf-postman` slice needs it (reordered 2026-12-22). |
| 18 | `IMP-047` CI pipeline stage separation | pf-svc-common, services, pf-db, pf-sheets, pf-postman, pf-improvements | 3-4.5 d | Owner request: PR checks validate, post-merge pipelines only deploy, migrate, or publish and verify. Keeps the `build` job on push; removes repeated validation without losing a gate. Needs the `IMP-025` first slice, `IMP-044`, `IMP-032`, and `IMP-043` first, `IMP-049` before the `pf-db` slice, and `IMP-037` before the `pf-postman` slice. |
| 19 | `IMP-038` measurement [OP] | none | 0.5 d | Measure cold start only; change nothing, and never raise `min-instances` without a cost decision. |
| 20 | `IMP-050` image reproducibility | pf-svc-common and the four service repositories | not estimated | Production images install without the lockfile on Python 3.12 while tests run on 3.14. Align them, one service at a time. After `IMP-047` and `IMP-048` (same repositories). |
| 21 | Tracking closures | improvements | 0.5 d | `IMP-015`, `IMP-017`, `IMP-019`, `IMP-008` (CI evidence missing); `IMP-020` after 2026-12-30. |
| 22 | Pre-allowlist package (deferred) | pf-svc-user, pf-db, pf-svc-income, proxy, reference | weeks | The owner stays the only user for a while, so this waits: `IMP-041`, `IMP-031` part 2, `IMP-034` (expand and contract), full `IMP-036`, `IMP-039`, then run the `IMP-040` gate (Blocked by `IMP-034`, `IMP-036`, `IMP-039`, and `IMP-041`, so it follows all four; reordered 2026-12-22). |
| 23 | Platform chain `IMP-022` to `IMP-028` | several | large | Deferred and re-scoped; costs and cheaper alternatives must be shown before any gate. The two cheap slices (`IMP-025` and `IMP-028`) were moved up to orders 13 and 14. |
| 24 | `IMP-059` Code Puppy enforcement of the agent limits | pf-base, pf-improvements | about 0.5 d for the inventory (inferred); implementation depends on the table | Registered 2026-12-20 after the intake gates (product and technical: approved with conditions; Level L). Project Queue rank 9 after `IMP-060` and `IMP-061` are inserted (it was 7, then 8; owner order of 2026-12-20: after `IMP-060`, which follows `IMP-055`; `IMP-061` was inserted directly before it on 2026-12-21); never in parallel with `IMP-058` or `IMP-055` slice 1a (same files). Code Puppy stays prepared as a contingency runtime, so no adapter is dropped now. |

Notes:

- Same repository, never in parallel. Proxy: `IMP-029` design (no code) with `IMP-042`, then
  the `IMP-029` implementation, then `IMP-056`, then `IMP-036`, then `IMP-048`. pf-svc-user: `IMP-031`
  part 1, `IMP-036`, `IMP-041`, `IMP-031` part 2. pf-db: `IMP-052`, `IMP-044`, `IMP-032`, `IMP-049`,
  `IMP-047`, `IMP-034`. pf-svc-common: `IMP-043`, `IMP-056`, `IMP-025` first slice, `IMP-047`,
  `IMP-050`. pf-postman: `IMP-032`, `IMP-037`, then `IMP-047`.
- Orders 6 to 9 touch different repositories and can run in parallel.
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
- Owner decisions of 2026-12-12: no interim manual sync, `IMP-029` goes first; `pf-sheets`
  authenticates as a workload; the new items are designed with `IMP-029` and registered
  separately; `IMP-042` and `IMP-044` are Level L with a minimal plan; editing the applied
  0026 and 0027 downgrades is accepted; the private template lives in `secrets/` and history
  is not rewritten unless it contains personal data; the owner stays the only user for a
  while.
- The cheap `IMP-025` slice (pin Actions by SHA, minimal permissions) and `IMP-028` slice (database-only restore drill on a disposable Neon branch) were moved up.
- The new items are registered as `IMP-045` and `IMP-046`; `IMP-042` and `IMP-044` are now Level L.
- `IMP-053` and `IMP-054` must never run in parallel: both change `.claude/hooks/readonly_bash.py`, `.claude/settings.json`, `.agents/catalog.yaml`, the orchestrator roster, `runtime-boundaries.md`, and `scripts/sync-agents.py`. The order is `IMP-029`, `IMP-053`, `IMP-054`, `IMP-043`, `IMP-055`, `IMP-045` (the owner approved the intake in conversation, 2026-12-14).
- `IMP-055` cloud operator agent, slice 1a (Scheduler pause, resume, and `RunJob`; API Gateway moved to a separate slice on 2026-12-20), sits at order 3e / Project Queue rank 7 (superseded 2026-12-19: rank 6 after the insertion of `IMP-058`, see the notes below), after `IMP-043` (rank 1 since 2026-12-16) and before `IMP-045`, by the owner's decision of 2026-12-15. It restarts only after `IMP-053` is accepted, `IMP-054` is released, and `IMP-043` is released. Slice 1b is unranked. Slice 1a closed with owner waivers on 2026-12-21 (criterion 10, the follow-ups and the 30-day acceptance were waived, not met). The Project wins on a difference.
- `IMP-056` ecosystem billing report was set to order 3a / Project Queue rank 1 on 2026-12-16; the same day the owner decided that `IMP-043` goes first (rank 1) and this item follows (the Project holds the rank). Its gateway route map and shared deploy workflow steps wait for `IMP-043`; it never runs in parallel with `IMP-046` (same proxy workload policy); its Postman change never runs in parallel with the `IMP-045` Postman change.
- Owner decision of 2026-12-18 (order superseded by 2026-12-22 where it lists an order): the Project `Queue rank` order for open items is now `IMP-056`, `IMP-053`, `IMP-054`, `IMP-055`, `IMP-044`, `IMP-032`, `IMP-025` first slice, `IMP-047`, `IMP-033`, `IMP-022`, `IMP-023`, `IMP-045`, then the previous order (`IMP-046`, `IMP-035`, `IMP-031`, `IMP-040`, `IMP-036`, `IMP-028`, `IMP-048`, `IMP-049`, `IMP-038`, `IMP-037`, `IMP-050`, `IMP-041`, `IMP-034`, `IMP-039`, `IMP-024`, `IMP-026`, `IMP-027`). `IMP-044`, `IMP-032`, and the `IMP-025` first slice move ahead of `IMP-047` because its plan lists them as hard dependencies. The Project wins over the order column of the table above where they differ. Accepted residual points: the soft dependencies `IMP-037` (before the `pf-postman` slice of `IMP-047`) and `IMP-049` (before `IMP-047` in the `pf-db` queue) stay behind it, so those slices of `IMP-047` wait for them; the `IMP-047` matrix refresh runs before `IMP-036`; `IMP-033` is no longer deferred and still needs the owner's variable-level decision and authorization; `IMP-022` and `IMP-023` still need authorization and a cost comparison before any gate.
- `IMP-057` (GCP auth without a silent fallback, Level L, security) was registered on 2026-12-18 after an intake review, at Project `Queue rank` 13 (superseded 2026-12-22: rank 19, still directly after `IMP-023`), directly after `IMP-023` (owner decision); every later item moves down by one. It is blocked by the `IMP-025` first slice (the same workflow and pins, and a per-consumer rollout) and never runs in parallel with `IMP-047` or `IMP-050` (same repository). Independently of the rank, the owner checks and, if unused, disables the legacy deployer keys now (read-only checks first).
- `IMP-058` (pf-git issue operations, Level L, security) was registered on 2026-12-19 after an intake review; the owner approved the order (after `IMP-054`, before `IMP-055`); the Project `Queue rank` was updated 2026-12-19 (the Project wins): `IMP-054` rank 4, `IMP-058` rank 5, `IMP-055` now 6, so `IMP-055` and every later item moved down by one (about 1 to 2 days of delay, inferred: the 1 to 1.5 days of effort plus slack). Resulting order of the head of the queue (superseded by 2026-12-22): `IMP-056`, `IMP-052` (rank 2, released), `IMP-053`, `IMP-054`, `IMP-058`, `IMP-055`, `IMP-044`, `IMP-032`, `IMP-025` first slice, `IMP-047`, `IMP-033`, `IMP-022`, `IMP-023`, `IMP-045`, then the previous order. The absolute numbers come from the 2026-12-18 order recorded above; `IMP-057` is already placed at rank 13 by its own note, so the owner reconciles the numbers when updating the Project, which wins on any difference. The owner sets the Project field.
- `IMP-059` (Code Puppy enforcement of the agent limits, Level L, security) was registered on 2026-12-20 after the two intake gates (both approved with conditions, applied). Project `Queue rank` 9 (was 7 by the owner's order of 2026-12-20, directly after `IMP-055`; `IMP-060` was then inserted at 7 by the owner's order of the same day, and `IMP-061` at 8 on 2026-12-21, so `IMP-059` and every later item moved down by one each time), never in parallel with `IMP-058` or `IMP-055` slice 1a (same files). Code Puppy is a contingency runtime for a Claude Code outage, so no adapter is dropped now. Until it lands, a Code Puppy `pf-coder` can commit, push and use `gh` with the stored token (documented residual).
- `IMP-060` (orchestrator project-management duties, Level L, process) was registered on 2026-12-20 after the two intake gates (both approved with conditions, applied); the owner approved it for the reduced cut (duties 1, 2, 3, 5, 6 and a one-line 7; status view, backlog and dependency watch deferred). By the owner's order it sits directly after `IMP-055` and before `IMP-059`: with `IMP-055` at Project `Queue rank` 6 and `IMP-059` at 7, `IMP-060` takes 7 and `IMP-059` and every later item move down by one. The Project holds the numbers and the owner sets them after approving the intake.
- `IMP-061` (agent naming, Level L, process) was registered on 2026-12-21 after the two intake gates (both approved with conditions, applied). By the owner's order it sits directly after `IMP-060` and before `IMP-059`: Project `Queue rank` 8, and `IMP-059` and every later item move down by one. The owner sets the Project numbers.
- Owner decision of 2026-12-22, after a dependency review: the Project `Queue rank` order for open items is `IMP-060` (7), `IMP-061`, `IMP-059`, `IMP-044`, `IMP-032`, `IMP-025` first slice, `IMP-049`, `IMP-037`, `IMP-047`, `IMP-033`, `IMP-022`, `IMP-023`, `IMP-057`, `IMP-045`, `IMP-046`, `IMP-035`, `IMP-031`, `IMP-036`, `IMP-028` first slice, `IMP-048`, `IMP-038`, `IMP-050`, `IMP-041`, `IMP-034`, `IMP-039`, `IMP-040`, `IMP-024`, `IMP-026`, `IMP-027` (rank 35). `IMP-049` and `IMP-037` now precede `IMP-047` (its `pf-db` and `pf-postman` slices need them), which replaces only the `IMP-037`/`IMP-049` residual of the 2026-12-18 note (its other residuals, such as the matrix refresh before `IMP-036` and `IMP-033`, `IMP-022` and `IMP-023` needing authorization, still stand); `IMP-040` follows its blockers `IMP-034`, `IMP-036`, `IMP-039`, and `IMP-041`. The `IMP-025` first slice stays ahead of the platform chain by the earlier owner decision; the `IMP-028` first slice is a database-only slice that depends only on `IMP-002`, so by the earlier owner decision it ranks (25) ahead of `IMP-024`, `IMP-026` and `IMP-027`, which precede the full `IMP-028` in the chain, but it ranks behind `IMP-033`, `IMP-022` and `IMP-023`. The owner sets the Project numbers; the Project wins on a difference.
- `IMP-062` (`pf-agt-git` sets the Project Status of one item, Level L, security) was registered on 2026-12-22 after the two intake gates (both approved with conditions, applied). By the owner's order it runs before `IMP-059`: its proposed Project `Queue rank` is the one `IMP-059` holds today, and `IMP-059` and every later item move down by one; this amends the order listed in the owner decision of 2026-12-22 above, which does not contain `IMP-062`. The owner sets the Project numbers; the Project wins on a difference.
- `IMP-063` (adopt the practices of the `security-audit` skill, Level L, security) was registered on 2026-12-22. By the owner's order it runs before `IMP-059`: its proposed Project `Queue rank` is 9, the one `IMP-059` holds today, and `IMP-059` and every later item move down by one; this amends the 2026-12-22 order, which does not contain `IMP-063`. The owner sets the Project numbers; the Project wins on a difference.
- `IMP-064` (deterministic security evidence scripts, Level M, security) was registered on 2026-12-22 directly after `IMP-063` (position `3g4`) and before `IMP-059`; it depends on `IMP-063` slice 1 merged. The owner sets the Project `Queue rank`; the Project wins on a difference.
- The GitHub Project `Queue rank` must be updated by the owner to match the 2026-12-22 dated note above, which is the authoritative rank order (the table no longer mirrors it).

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
