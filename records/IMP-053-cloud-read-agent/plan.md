# Plan: cloud read-only agent

Date: 2026-12-14

Status: accepted by the owner 2026-12-18 (slices 1 and 2); closed

Level: L

Scope: Ordered slices to deliver the read-only cloud agent; provisional until the brief is frozen and the recommendation is approved.

Related artifacts: `brief.md`; `records/IMP-054-git-operations-agent/plan.md`

Approved: 2026-12-18 by the owner (conversation): slice 1 accepted ("Lo apruebo"); slice 2 (Neon) accepted ("Lo Acepto")

Superseded-by: none

Effort estimate: about 1 to 2 days per slice (inferred, to be sized).

## Dependencies

- Blocked by: `IMP-029` closed (position in `portfolio-roadmap.md`); for the Neon slice (brief slice 2) also `IMP-052`.
- Blocks: `IMP-055` (unranked; its intake restarts after `IMP-053` is accepted and `IMP-054` is released).
- Never in parallel with `IMP-054` (same `pf-base` files: `.claude/hooks/readonly_bash.py`, `.claude/settings.json`, `.agents/catalog.yaml`, the orchestrator roster, `runtime-boundaries.md`, `scripts/sync-agents.py`).
- The Neon slice (brief slice 2, plan steps 6 and 7) never runs in parallel with `IMP-044` (`pf-db` lane).
- Guard files (`.claude/hooks/readonly_bash.py`, `coder_guard.py`, `.claude/settings.json`, `.claude/agents/pf-coder.md`, and the hook tests) cannot be written by `pf-coder` (`docs/agents/hardening-status.md`). Those edits are marked [OP]: the owner applies them, or the main session applies them only after the owner explicitly and narrowly opens the guard for that slice (as was done for the `IMP-029` runner tests). `pf-coder` does only the non-guard files. This applies to steps 3 and 4.
- Numbering: "brief slice" means brief slice 1 (GCP) or 2 (Neon); "step" means the numbered items below.

## Steps

Order: step 1 contract and checks; brief slice 1 (GCP) is steps 2 to 5; brief slice 2 (Neon) is steps 6 and 7; step 8 close-out. Each step is sized for one `pf-coder` run unless marked [OP] (owner action).

### Step 1: contract and live investigation checks (first)

- [x] [OP] Live checks before the decision gate (done 2026-12-18, recorded in `investigation.md`): PUBLIC grants on tables; PUBLIC `CREATE` on schema `public` and the Postgres version; `pf-db` default privileges for the new role; the service-account key policy; log retention and the expiry date of the logs still needed.
- [x] Contract of what may be read (verbs, roles, log view, Neon tables): `recommendation.md` sections 2 and 3, as amended by the gate conditions and owner decisions of 2026-12-18. The `workflow.md` decision (when the agent is used, Cloud Shell as the fallback) is written in the section "GCP access via Cloud Shell scripts", effective from the release of this item.
- [x] Decide the write-mode Neon MCP connector: decided 2026-12-18 by the owner, deny it for PF agents (see the brief, blocking condition 7).
- [x] [OP] Enforce the denial: a deny rule for the connector's tools in `.claude/settings.json` (guard file), with a live probe that a PF agent cannot call a write tool of the connector. Done 2026-12-18 in `pf-base` #123 (rules for `mcp__claude_ai_Neon` and `mcp__plugin_neon_neon`); live probe passed in the main session and in a `general-purpose` subagent, with Todoist as the working control.
- Files: `records/IMP-053-cloud-read-agent/` (investigation, recommendation), `workflow.md`.
- Exit: contract written; checks recorded in sanitized form; open decisions answered by the owner.

### Step 2: GCP identity [OP]

Status 2026-12-18: done (snapshot, finding 1, identity created and verified); see `identity-created.md`.

- [x] Snapshot the current IAM policy (sanitized copy kept for rollback): done 2026-12-18 in `iam-snapshot.md`, with four findings to resolve before creating the identity.
- [x] Finding 1 of `iam-snapshot.md` resolved 2026-12-18: the project-level `roles/iam.serviceAccountTokenCreator` held by a Firebase admin service account was removed (`--condition=None`; read back: no project-level token-creator binding remains; rollback is `add-iam-policy-binding` with the same role and member).
- [x] Create the dedicated service account, with token-creator held only by the owner; bind the custom role; set the log view. Done 2026-12-18, evidence in `identity-created.md` (one log-view filter limit found there).
- Exit: effective roles listed in sanitized form; no Basic Viewer, no invoke, no secret access; invoke holders on every PF service do not include the identity.

### Step 3: `pf-base` guard hardening [OP]

- [x] Make the unknown-agent pass-through in `.claude/hooks/readonly_bash.py` fail closed, or add a drift test requiring every Bash-capable agent to carry its own guard. `IMP-053` always lands this fix and it goes first; `IMP-054` only verifies it. Done 2026-12-18: `pf-base` #123 (fail closed for unknown types, drift test `test_agents_hook_drift.py`) and #124 (live probe showed #123 alone had no effect in built-in subagents, because the hook was registered only in `pf-*` frontmatter; it is now registered session-wide in `.claude/settings.json`). Live probes after #124 passed: `touch` denied in `general-purpose` and `Explore`, main session and `pf-coder` unaffected. Not probed live: `pf-tester`.
- Files: `.claude/hooks/readonly_bash.py`, its tests, `GUARD_FILES` in `coder_guard.py` (all guard files: [OP], applied by the owner or by the main session after the owner opens the guard for this step).
- Exit: guard-file edits applied under [OP]; hook tests pass; an unknown agent type is probed live and gets the full check. Met 2026-12-18 (hook suite 1002 passed).

### Step 4: `pf-base` agent, wrapper, hook (GCP)

- [x] Done 2026-12-18 (`pf-base` #126, main session at the owner's order): role file, wrapper pinning the dedicated configuration directory and token file, verb allowlist, catalog, orchestrator roster, `runtime-boundaries.md`, and a `scripts/sync-agents.py` per-runtime exclusion (no Code Puppy output).
- [x] [OP] Done 2026-12-18 in #126: guard-file edits: the new hook blocking the listed flags and verbs, `GUARD_FILES` and `coder_guard.py`, `.claude/settings.json` (Read-deny rule), `.claude/agents/pf-coder.md` if touched, and the hook tests; applied by the owner or by the main session after the owner opens the guard for this step. If the wrapper is itself a guard file, it is [OP] too.
- Exit: guard-file edits applied under [OP]; unit tests pass; every hook probed live with each agent type; an expired token fails clearly with no fallback.

### Step 5: GCP probes [OP]

- [x] Acceptance criteria 1, 2, 3, 5, 7, 9 probed 2026-12-18; see `probes.md`.
- Exit: sanitized transcript recorded here.

### Step 6: `pf-db` role script and matrix (Neon, brief slice 2)

Status 2026-12-18: the script, the verification SQL, the drift check (`make agent-role-check`) and `docs/agent-read-role.md` are written in `pf-db` (pull request pending). The owner runs the script and the check next. `REF_EXPORT_JOB` is excluded on purpose (job tracking, not reference data); the readable set is the four rate tables and `alembic_version`.

- [x] Done 2026-12-18 (`pf-db` #56 to #59): login role script following the runtime role script precedent: no superuser, create-db, create-role, or bypass-RLS; connection limit 1 to 2; statement timeout; `CONNECT` plus `SELECT` on reference-domain tables and `alembic_version` only; matrix and docs updated; a drift check that no payroll table is granted.
- [x] [OP] The owner ran it 2026-12-18 (the role grants mode exited 0); effective privileges checked with the role's own credential, see `probes.md`.
- Exit: `pf-db` validation passes; privileges listed in sanitized form.

### Step 7: Neon wrapper and probes

- [x] Done 2026-12-18 (`pf-base` #127): five fixed queries in the wrapper instead of query files, so no SQL comes from the agent. Original item: Neon wrapper and pre-approved query files (second layer); approximate counts from `pg_stat_user_tables`.
- [x] Probes done 2026-12-18, see `probes.md`: `INSERT` into an existing reference table denied; `SELECT` on an existing payroll table denied; privilege check across all tables.
- Exit: acceptance criteria 1, 3, 4, 5 for Neon met with sanitized evidence.

### Step 8: close-out

- [x] Docs checklist, done 2026-12-18: `workflow.md` (decision and mint command), `.agents/shared/runtime-boundaries.md` and the orchestrator roster and "Evidence and access" bullet (`pf-base` #126), and the `IMP-029` contract line (section 14 of its `contract.md`). Original list: `workflow.md`, `.agents/shared/runtime-boundaries.md`, `.agents/roles/pf-orchestrator.md` ("Evidence and access" bullet: it describes Cloud Shell as the only route and "no implicit mutation authority"), and one documentation line on the `IMP-029` contract (control plane only, never in `workload_policy`, never holding invoke, never sending `X-PF-*`).
- [x] Done 2026-12-18: the coordination Issue (pf-base#114) was updated at the owner's order, and the owner accepted both slices. Original item: Update the coordination Issue (pf-base#114) and record the owner's acceptance. Both stay with the owner: agents do not touch Issues, and an `Approved:` line is the owner's record. Neon slice (steps 6 and 7) is a separate owner decision.

## Rollout and rollback

Rollout follows the step order: contract and `workflow.md` decision, live investigation checks, then brief slice 1 (GCP: IAM snapshot and creation by the owner, `pf-base` agent, wrapper, hook, GCP probes), then brief slice 2 (Neon: `pf-db` role script and matrix pull request, the owner runs it, effective-privilege check, Neon probes). Rollback: revert the `pf-base` pull request; remove the IAM bindings and delete the service account; revoke the grants, drop the role, and invalidate its password. No data changes. Check each reverse step against the IAM snapshot; the hook suite must pass on the reverted tree.

## Validation checklist

- [ ] `pf-base` hook tests pass on the new tree and on the reverted tree.
- [ ] `python3 scripts/sync-agents.py` output consistent; no Code Puppy output for this agent.
- [ ] Documentation links and language checks pass in each repository.
- [ ] Live probes follow the validation rule: a write probe must target something that would otherwise succeed.
- [ ] No account ID, project ID, or service-account email in any artifact.

## Follow-ups

- `IMP-055` `cloud-operator-agent`: unranked; restart its intake when `IMP-053` is accepted and `IMP-054` is released.

## Change log

- 2026-12-14: registered after intake review; owner approved the intake in conversation; Approved remains pending until the brief is frozen.
- 2026-12-18: owner decision recorded: the write-mode Neon MCP connector is denied for PF agents (not narrowed to read-only). Enforcement is a guard-file edit [OP], listed in step 1.
- 2026-12-18: the owner approved and froze the brief in the conversation. The plan stays provisional (`Approved: pending`) until the recommendation is approved.
- 2026-12-18: step 1 live investigation checks done and recorded in `investigation.md` (PUBLIC grants and schema `CREATE` clean, no `pf_*` default privileges, no key-creation policy, `_Default` logs 30 days). Still open in step 1: the contract of what may be read and the `workflow.md` decision, which the recommendation drafts.
- 2026-12-18: the product and technical decision gates returned APPROVED WITH CONDITIONS; the owner accepted the scope decisions (see the recommendation and the brief amendments). The plan now covers slice 1 (GCP, core read set) and `pf-base` pull request A first and alone; the Neon steps 6 and 7 wait for a separate owner decision after slice 1.
- 2026-12-18: the owner approved the recommendation with the gate conditions. The plan stays provisional (`Approved: pending`) until it is revised for slice 1 and `pf-base` pull request A.
- 2026-12-18: step 3 done and the Neon denial of step 1 enforced and probed live (`pf-base` #123, #124, #125). Step 2: sanitized IAM snapshot recorded in `iam-snapshot.md` (`pf-improvements` #136) with four findings; the identity is not created, blocked on the owner resolving the project-level token-creator binding. Remaining: contract and `workflow.md` decision (step 1), identity creation (step 2), steps 4 to 8; Neon steps 6 and 7 wait for a separate owner decision.
- 2026-12-18: contract and `workflow.md` decision written (step 1 closed). Project-level token-creator binding removed by the main session at the owner's explicit order (step 2 blocker cleared). Next: the live checks before the custom role, then the identity creation [OP].
- 2026-12-18: step 2 done: identity created and verified at the owner's explicit order (`identity-created.md`). Open question for the owner: the log view cannot cover Scheduler job logs or `gcp-scheduler-runner` (filter depth limit 1); a second view would. Next: step 4 (agent, wrapper, hook).
- 2026-12-18: steps 4 and 5 done: `pf-cloud-reader` and its wrapper merged (`pf-base` #126), two more log views created (Scheduler, `gcp-scheduler-runner`), and the GCP probes recorded in `probes.md`. Remaining: step 8 close-out (docs checklist, coordination Issue, owner acceptance). Neon steps 6 and 7 wait for a separate owner decision.
- 2026-12-18: step 8 docs checklist done (the `IMP-029` contract line is section 14 of its `contract.md`). Left for the owner: the coordination Issue update and the acceptance.
- 2026-12-18: the owner accepted slice 1 ("Lo apruebo") and ordered the Neon slice to start, since `IMP-052` is deployed and `IMP-044` has not started. The coordination Issue (pf-base#114) was updated at the owner's order. Step 6 written in `pf-db`.
- 2026-12-18: the Neon slice is delivered: `pf-db` #56 to #59 (role script, matrix, drift check, grants on the owner's connection) and `pf-base` #127 (five fixed queries). Incidents on the way, recorded for the process: the first grant run was a silent no-op because the administrative user does not own the tables; the second attempt printed the schema owner's connection string through a `psql` error, so that password was rotated by the owner; the script now hides connection strings and never silences errors. Evidence in `probes.md`. Left for the owner: the acceptance of slice 2.
- 2026-12-18: the owner accepted slice 2 (Neon) ("Lo Acepto") and confirmed that the rotation of the schema owner's password left its dependents working. IMP-053 is closed. Follow-ups: `IMP-055` restarts its intake once `IMP-054` is released; the Neon grant matrix needs an explicit decision for every new reference table.
