# Plan: cloud operator agent

Date: 2026-12-15

Status: planned

Level: L

Scope: Ordered steps to deliver the mutating cloud operator agent for slice 1a, reduced on 2026-12-20 to Cloud Scheduler `pause`, `resume` and `RunJob` only; provisional until the recommendation is approved. The API Gateway class (former steps 6 and 7), slice 1b (Cloud Run deploys) and every class outside 1a are not planned here.

Related artifacts: `brief.md`; `records/IMP-053-cloud-read-agent/plan.md`; `records/IMP-054-git-operations-agent/plan.md`; `records/IMP-043-gateway-config-drift-check/plan.md`; `scripts/imp-055-gcp-01.sh` (the read-only 90-day count, not versioned)

Approved: pending

Superseded-by: none

Effort estimate: about 1.5 to 3 days of engineering for the Scheduler-only 1a, plus owner time for IAM setup and live probes (owner cut of 2026-12-20, brief decision 4; the steps added on 2026-12-21 sit inside this range or the owner is told).

## Dependencies

- Blocked by: `IMP-053` accepted (the wrapper pattern, the post-state verification, and the unknown-agent fail-closed fix; met 2026-12-18), `IMP-054` released (met 2026-12-20), and `IMP-029` released (true; the `RunJob` target surface). `IMP-043` is not needed for 1a (it concerned the API Gateway class only).
- Blocks: slice 1b, the API Gateway slice and any later class (each needs its own intake).
- Position: Queue rank 7 (owner order of 2026-12-15).
- Never in parallel with `IMP-053` or `IMP-054` (same `pf-base` files: `.claude/hooks/readonly_bash.py`, `.claude/settings.json`, `.agents/catalog.yaml`, the orchestrator roster, `runtime-boundaries.md`, `scripts/sync-agents.py`).
- Guard files (`.claude/hooks/readonly_bash.py`, `coder_guard.py`, `.claude/settings.json`, `.claude/agents/pf-coder.md`, the new hook and wrapper, and the hook tests) cannot be written by `pf-coder` (`docs/agents/hardening-status.md`). Those edits are marked [OP]: the owner applies them, or the main session applies them only after the owner explicitly and narrowly opens the guard for that step. `pf-coder` does only the non-guard files.
- Numbering: "step" means the numbered items below; "slice" means the brief slices.

## Steps

Order: step 1 decisions and pre-gate checks; steps 2 to 5 are the Scheduler part; steps 6 and 7 (API Gateway) are deferred out of 1a; step 8 acceptance and close-out. Each step is sized for one `pf-coder` run unless marked [OP] (owner action).

### Step 1: decisions and pre-gate checks (first)

- [x] (2026-12-20, see "Owner decisions recorded" in the brief; decision 5 stays open until the pre-gate count) The owner records, in writing, decision 3 (re-acceptance of the residual risk with the boundary wording of the brief) and decision 4 (cost cap for slice 1a, or a cut to the Scheduler part), and answers decisions 2 (credential source, recommended option b), 5 (project-wide grant), 7 (permission mode), 8 (Data Access logs), 9 (`RunJob` minimum interval), and 10 (whether 1b waits for `IMP-048` and `IMP-036`).
- [x] (2026-12-21, results in the brief, "Scheduler pre-gate results") [OP] Scheduler pre-gate script, prepared by `pf-coder` under the `workflow.md` script flow: throwaway service account and custom role (pause, resume, `RunJob`, no `jobs.update`), `testIamPermissions`, a resource-name condition with two probe jobs, a sanitized count of non-PF Scheduler jobs, and the check of whether the owner's own role already includes `iam.serviceAccounts.getAccessToken`.
- [ ] (deferred out of 1a, own intake) [OP] API Gateway pre-gate probes: gateway permission set, resource-level binding, `actAs`, config create plus rollback.
- [x] (2026-12-21) [OP] Default ADC: it exists on the owner's machine; the owner decided not to revoke or narrow it and accepted the residual as written (decision 3).
- [x] (2026-12-21) Decision 5 answered: project-wide grant accepted (option A). Gate reviews of 2026-12-21 and owner decisions 1 to 3 are recorded in the recommendation, section 9.
- Files: `records/IMP-055-cloud-operator-agent/` (results in sanitized form, the recommendation).
- Exit: results recorded; decisions 3 and 4 in writing; the recommendation drafted and its gate passed.

### Step 2: GCP identity [OP]

- [ ] Snapshot the current IAM policy (sanitized copy for rollback).
- [ ] Create the dedicated service account and one project-wide custom role (pause, resume, `RunJob`; Cloud Scheduler does not evaluate per-resource conditions, so there is no per-resource role), bind it, and give the owner the token-creator binding.
- [ ] Enable token-creator Data Access logs; measure the cost in Billing and name the log view; turn the setting off if the cost is not small.
- Exit: effective permissions listed in sanitized form with no `setIamPolicy`, `jobs.update`, deletions, or Secret Manager; `testIamPermissions` for `jobs.update`, `jobs.delete` and `setIamPolicy` returns none; invoke holders on every PF service do not include the identity; the kill switch is identified (the owner's token-creator binding).

### Step 3: `pf-base` guard prerequisite [OP]

- [x] Verified 2026-12-18: `IMP-053` landed the unknown-agent fail-closed fix (`pf-base` #123 and #124) and probed it live; see `IMP-054` plan slice 2 for the design, which differs from the original wording (hook registered session-wide, an explicit pass set, a drift test, the main thread unguarded). Original item: verify that `IMP-053` landed the unknown-agent fail-closed fix in `.claude/hooks/readonly_bash.py` (`IMP-054` verified it too). If it is missing, stop; this agent cannot ship without it.
- Exit: fix present; an unknown agent type probed live and getting the full check.

### Step 4: `pf-base` agent, wrapper, hook (Scheduler)

- [ ] Non-guard files (`pf-coder`): role file (Bash only, no Edit or Write), a wrapper entry point separate from the `IMP-053` one with a hard-coded configuration and verb allowlist, `.agents/catalog.yaml`, the orchestrator roster, `runtime-boundaries.md`, and the `scripts/sync-agents.py` per-runtime exclusion (no Code Puppy output).
- [ ] [OP] Guard-file edits: the new hook scoped to this `agent_type` and fail-closed, every new file added to `GUARD_FILES` explicitly (not only a directory), the session-wide deny of calling the wrapper by any other agent type in `.claude/settings.json`, the Read-deny rule for the configuration and credential files, and the hook tests. Applied by the owner or by the main session after the owner opens the guard for this step.
- [ ] Wrapper rules: exact argument-shape allowlist; empty environment with fixed PATH, fixed absolute `gcloud` path and fixed interpreter; a named `gcloud` configuration with a property allowlist and `CLOUDSDK_CONFIG` set by the wrapper; impersonated account pinned by a hash constant and the impersonation flag in argv on every call; effective-account check; exact (alias to name and location) pairs, never a prefix, the non-PF runner job excluded; wrapper integrity against a hash held outside the workspace; no retry; output format fixed with redaction; an append-only local invocation log.
- [ ] `RunJob` state file: 0600, outside the workspace, with a lock, written before the call; corrupt means refuse; a timeout counts as an attempt and reports "outcome unknown"; only the owner resets it.
- [ ] [OP] Literal-name block for the new wrapper in `coder_guard.py`, and the role file added by name to the guard-file regex (it is a regex over `.claude/hooks` and `.claude/agents`).
- [ ] [OP] `gcloud` added to `SECRET_DIRS` of the read-only hook, with a live probe.
- [ ] [OP] `READ_ONLY_AGENTS` and dispatch entries, and the drift test.
- [ ] [OP] Operator guard for `permission_mode`: deny unless the default mode (deny when the field is missing), `ask` showing verb, job alias and location; every operation needs an owner-quoted command naming alias and verb; post-state check with `scheduler-jobs-describe` only (fixed fields), never `logs-read`. Probe that the payload carries `permission_mode` inside a subagent.
- Exit: guard-file edits applied under [OP]; unit tests pass; every hook probed live with each agent type; an expired or removed binding fails closed with no fallback.

### Step 5: Scheduler probes [OP]

- [ ] Before the first live `RunJob`: idempotency of each hard-coded target checked, or the owner's acceptance recorded.
- [ ] Acceptance criteria 1 (Scheduler), 2, 3, 4, 5, 6, 7, 8, 11 (Scheduler part), 12, and 15 (including the non-PF runner job refusal).
- Exit: sanitized transcript recorded here.

### Step 6: API Gateway wrapper (DEFERRED out of 1a, own intake after `IMP-043`; kept for reference)

- [ ] Wrapper rules for the gateway class: the spec read by the wrapper itself from a fixed path at an owner-quoted SHA (shown in the confirmation prompt), written to a fresh 0700 temporary directory and deleted afterwards; the config ID generated by the wrapper; the backend account read from the active config at run time; the `IMP-043` drift check and the content check before creating a config; the active config ID recorded before every update; never allowed: API or gateway creation and deletion, config deletion, gateway IAM bindings, `--flags-file`, `@file` values, `--grpc-files`, `--labels`, `--verbosity`, `--log-http`, and `--async`; synchronous wait with a timeout and no retry.
- [ ] [OP] The matching guard-file edits and hook tests.
- Exit: unit tests pass; the content check rejects a spec whose backend address is not the proxy.

### Step 7: API Gateway probes [OP] (DEFERRED out of 1a, including the gateway probe)

- [ ] Acceptance criteria 1 (gateway), 2, 6 (gateway rollback to the recorded config ID), 11 (gateway part), and 14.
- Exit: sanitized transcript recorded here.

### Step 8: acceptance and close-out

- [ ] 30-day acceptance period (criterion 10): at least 10 `RunJob`, and at least 2 pause and 2 resume exercised on purpose (owner decision of 2026-12-21), the owner ran none by hand; attested by the owner and checked against the local invocation log (owner-as-caller cannot be separated from a bypass).
- [ ] Docs checklist: `workflow.md` (when the agent is used; Cloud Shell remains the fallback; the operations that stay in Cloud Shell; a resume can undo a pause the owner made during an incident), `.agents/shared/runtime-boundaries.md`, `.agents/roles/pf-orchestrator.md` ("Evidence and access"), `docs/agents/hardening-status.md`, and one line on the `IMP-029` contract (control plane only, never in `workload_policy`, never holding invoke, never sending `X-PF-*`).
- [ ] Update the coordination Issue; the owner records the acceptance.

## Rollout and rollback

Rollout follows the step order: decisions and pre-gate checks, the owner creates the identity with a policy snapshot, the `pf-base` agent and Scheduler probes, then the 30-day acceptance. The gateway wrapper is out of 1a. Sessions restart to load new definitions.

Rollback: revert the `pf-base` pull request (the hook suite must pass on the reverted tree); remove the owner's token-creator binding, then the role bindings, then the custom role and the service account; turn off the Data Access setting; delete the named `gcloud` configuration and the `RunJob` state file; restart sessions. A paused job is never resumed automatically: the owner checks job state. No data changes. Check each reverse step against the IAM snapshot.

## Validation checklist

- [ ] `pf-base` hook tests pass on the new tree and on the reverted tree.
- [ ] `python3 scripts/sync-agents.py` output consistent; no Code Puppy output for this agent.
- [ ] Documentation links and language checks pass in each repository.
- [ ] Live probes follow the validation rule: a write probe must target something that would otherwise succeed.
- [ ] A scan of the repositories, records, and probe transcripts finds no account ID, project ID, service-account email, token, or connection string.

## Follow-ups

- Slice 1b (Cloud Run deploys): its own intake; waits for `IMP-048` and `IMP-036`.
- Out of slice 1, each needing its own intake: IAM policy writes, IAM objects and API keys, Secret Manager version changes, and Neon (slice 2).
- Code Puppy enforcement for every agent: `pf-base`, owner.
- Recommendation: write it after step 1 and its gate; it records the design decision and the per-class risk acceptance.

## Change log

- 2026-12-15: plan created after intake round 4 (product and technical: APPROVE WITH CONDITIONS to rank slice 1a only, Queue rank 23). Approved remains pending.
- 2026-12-15: position set by the owner at Queue rank 7, after `IMP-043` (rank 6) and before `IMP-045`; the gateway dependency on `IMP-043` is satisfied by the order.
- 2026-12-18: `IMP-053` was accepted and closed; its unknown-agent fail-closed fix is verified (step 3) and the prerequisite "`IMP-053` accepted" is met. See "Prerequisites update" below. Everything else stays open.

- 2026-12-20: the owner decided 2, 3, 4, 7, 8, 9 and 10 (brief, "Owner decisions recorded"): slice 1a is cut to the Scheduler part; the gateway class moves to its own slice. Steps 6 and 7 (API Gateway) are therefore out of 1a until a new intake. Next: the Scheduler pre-gate script.
- 2026-12-21: Scheduler pre-gate run three times (condition by ID, by number, project-wide control). Cloud Scheduler does not evaluate `resource.name` conditions; the owner accepted a project-wide grant limited by the wrapper (decision 5, option A). Remaining step 1 items: the default-ADC check. Next: the recommendation for slice 1a.

- 2026-12-21: three gate reviews (recommendation section 9) and owner decisions 1 to 3 applied: scope and effort set to the Scheduler-only 1a, steps 6 and 7 deferred, `IMP-054` recorded as released 2026-12-20, `IMP-043` not needed for 1a, decision 5 answered, step 2 one project-wide role, and new steps in 2, 4 and 5. Approved remains pending.

## Prerequisites update (2026-12-18)

`IMP-053` was accepted and closed. For this item that settles the "`IMP-053` accepted" prerequisite and the unknown-agent fail-closed check of step 3. Still open: `IMP-054` released, `IMP-043` released for the API Gateway class, the pre-gate checks, and the owner's decisions 3 and 4. Facts from `IMP-053` to use when this item restarts its intake:

- The read agent exists (`pf-cloud-reader`, with a token the owner mints for under 55 minutes) and can confirm Cloud Run, Scheduler and IAM state after an operation; Scheduler job logs are readable through its own log view.
- A project-level `roles/iam.serviceAccountTokenCreator` held by a Firebase admin service account, which let it mint tokens for any service account in the project, was removed on 2026-12-18. The kill switch of this item (the owner's token-creator binding on its dedicated account) must be re-checked against the current IAM policy: pre-gate check 3 should list every holder of token-creator and `serviceAccountUser` first.
- This item needs its own wrapper, hook rule and agent type; the `IMP-053` ones are not reused (`pf_cloud_read.py` allows reads only).

## Probe transcript

(empty; recorded by steps 5 and 7)
