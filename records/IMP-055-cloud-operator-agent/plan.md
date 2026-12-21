# Plan: cloud operator agent

Date: 2026-12-15

Status: planned

Level: L

Scope: Ordered steps to deliver the mutating cloud operator agent for slice 1a, reduced on 2026-12-20 to Cloud Scheduler `pause`, `resume` and `RunJob` only; provisional until the recommendation is approved. The API Gateway class (former steps 6 and 7), slice 1b (Cloud Run deploys) and every class outside 1a are not planned here.

Related artifacts: `brief.md`; `records/IMP-053-cloud-read-agent/plan.md`; `records/IMP-054-git-operations-agent/plan.md`; `records/IMP-043-gateway-config-drift-check/plan.md`; `scripts/imp-055-gcp-01.sh` (the read-only 90-day count, not versioned)

Approved: 2026-12-21 by the owner (conversation, "Aprueba"), slice 1a (Cloud Scheduler pause, resume, RunJob) only, with the conditions of the product, technical and security reviews recorded in `recommendation.md` (sections 7 and 9). Slice 1b and the API Gateway class are not approved.

Superseded-by: none

Effort estimate: about 1.5 to 3 days of engineering for the Scheduler-only 1a, plus owner time for IAM setup and live probes (owner cut of 2026-12-20, brief decision 4; the steps added on 2026-12-21 sit inside this range or the owner is told).

## Dependencies

- Blocked by: `IMP-053` accepted (the wrapper pattern, the post-state verification, and the unknown-agent fail-closed fix; met 2026-12-18), `IMP-054` released (met 2026-12-20), and `IMP-029` released (true; the `RunJob` target surface). `IMP-043` is not needed for 1a (it concerned the API Gateway class only).
- Blocks: slice 1b, the API Gateway slice and any later class (each needs its own intake).
- Position: Queue rank 7 (owner order of 2026-12-15).
- Never in parallel with `IMP-053` or `IMP-054` (same `pf-base` files: `.claude/hooks/readonly_bash.py`, `.claude/settings.json`, `.agents/catalog.yaml`, the orchestrator roster, `runtime-boundaries.md`, `scripts/sync-agents.py`).
- Guard files (`.claude/hooks/readonly_bash.py`, `coder_guard.py`, `.claude/settings.json`, `.claude/agents/pf-coder.md`, the new agent adapter in `.claude/agents`, the new hook and the wrapper (both under `.claude/hooks`), the hook tests, and `scripts/sync-agents.py`) cannot be written by `pf-coder` (`docs/agents/hardening-status.md`). Those edits are marked [OP]: the owner applies them, or the main session applies them only after the owner explicitly and narrowly opens the guard for that step. `pf-coder` does only the non-guard files.
- Decision ids: `D20-n` (2026-12-20) and `D21-n` (2026-12-21), as in the brief; D21-4 records that the agent works only in normal permission mode.
- Numbering: "step" means the numbered items below; "slice" means the brief slices.

## Steps

Order: step 1 decisions and pre-gate checks; steps 2 to 5 are the Scheduler part; steps 6 and 7 (API Gateway) are deferred out of 1a; step 8 acceptance and close-out. Each step is sized for one `pf-coder` run unless marked [OP] (owner action).

### Step 1: decisions and pre-gate checks (first)

- [x] (2026-12-20, see "Owner decisions recorded" in the brief; D21-5 was answered 2026-12-21 after the pre-gate) The owner records, in writing, D20-3 (re-acceptance of the residual risk with the boundary wording of the brief) and D20-4 (cost cap for slice 1a, or a cut to the Scheduler part), and answers D20-2 (credential source, option b), D21-5 (project-wide grant), D20-7 (permission mode), D20-8 (Data Access logs), D20-9 (`RunJob` minimum interval), and D20-10 (whether 1b waits for `IMP-048` and `IMP-036`).
- [x] (2026-12-21, results in the brief, "Scheduler pre-gate results") [OP] Scheduler pre-gate script, prepared by `pf-coder` under the `workflow.md` script flow: throwaway service account and custom role (pause, resume, `RunJob`, no `jobs.update`), `testIamPermissions`, a resource-name condition with two probe jobs, a sanitized count of non-PF Scheduler jobs, and the check of whether the owner's own role already includes `iam.serviceAccounts.getAccessToken`.
- [ ] (deferred out of 1a, own intake) [OP] API Gateway pre-gate probes: gateway permission set, resource-level binding, `actAs`, config create plus rollback.
- [x] (2026-12-21) [OP] Default ADC: decided 2026-12-21, not narrowed, residual accepted (D20-3 wording); it exists on the owner's machine and is not revoked.
- [x] (2026-12-21) D21-5 answered: project-wide grant accepted (option A). Gate reviews of 2026-12-21 and owner decisions D21-1 to D21-4 are recorded in the recommendation, section 9.
- Files: `records/IMP-055-cloud-operator-agent/` (results in sanitized form, the recommendation).
- Exit: results recorded; D20-3 and D20-4 in writing; the recommendation drafted and reviewed (gate status: reviewed; conditions applied in the record; owner approved 2026-12-21).

### Step 2: GCP identity [OP]

- [x] (2026-12-21, applied by the owner with the owner-run script, local and never committed; verified by the script's own checks, see the brief, "Step 2 applied") Snapshot the current IAM policy (sanitized copy for rollback).
- [x] (2026-12-21, same run) Create the dedicated service account and one project-wide custom role (pause, resume, `RunJob`; Cloud Scheduler does not appear to evaluate per-resource conditions (an inference from two tries and a control run), so there is no per-resource role), bind it, and give the owner the token-creator binding.
- [x] (2026-12-21, owner-reported from the owner's terminal: the read agent's account holds `roles/cloudscheduler.viewer` unconditionally ("None" was chosen because the project policy has conditional bindings), the reader read the probe job state, and the operator account holds only its custom role as shown in the policy listing; the contents of the custom roles, including the reader's, were not inspected) Read-agent prerequisite for the post-state check (step 4): the `IMP-053` read agent's service account must hold `cloudscheduler.jobs.get`, and the operator role must not (it has no `jobs.get`); the owner mints the read agent's token for each check (under 55 minutes). The read agent's wrapper implements `scheduler-jobs-describe` with fixed fields (verified live 2026-12-21, owner-reported). That the operator role has no `jobs.get` rests on the Step 2 script check, not on an inspection of the role contents.
- [x] (2026-12-21, adjusted, see the brief, "Adjustment to D20-8") Enable the Data Access logs (`DATA_READ`, `DATA_WRITE`) on the whole IAM service; the service-level config for token creation alone was rejected by Google.
- [ ] Follow-up (owner, 2026-12-24 to 2026-12-28, 3 to 7 days after enabling): read the cost in Billing, name the log view, and apply D20-8 (turn the setting off if the cost is not small). Not measured yet.
- [ ] Follow-up (step 5 live probes): verify that this config captures service-account token generation (`GenerateAccessToken`) events by looking for the owner's own token call in the logs. Not verified.
- Step 2 result (2026-12-21): applied and verified by the script's own checks, except the two open follow-ups above and the read-agent prerequisite item. The exit conditions below are met as listed in the brief ("Step 2 applied") EXCEPT these parts, which are unchecked or not evidenced: invoke holders were checked at service level on only the 7 listed Cloud Run services (not every PF service; inherited folder or organization bindings not checked), and any Secret Manager exposure was not checked.
- Exit: effective permissions listed in sanitized form with no `setIamPolicy`, `jobs.update`, deletions, or Secret Manager; `testIamPermissions` for `jobs.update`, `jobs.delete` and `setIamPolicy` returns none; invoke holders on every PF service do not include the identity; the kill switch is identified (the owner's token-creator binding). Limit: see "Step 2 result" above for the parts not checked.

### Step 3: `pf-base` guard prerequisite [OP]

- [x] Verified 2026-12-18: `IMP-053` landed the unknown-agent fail-closed fix (`pf-base` #123 and #124) and probed it live; see `IMP-054` plan slice 2 for the design, which differs from the original wording (hook registered session-wide, an explicit pass set, a drift test, the main thread unguarded). Original item: verify that `IMP-053` landed the unknown-agent fail-closed fix in `.claude/hooks/readonly_bash.py` (`IMP-054` verified it too). If it is missing, stop; this agent cannot ship without it.
- Exit: fix present; an unknown agent type probed live and getting the full check.

### Step 4: `pf-base` agent, wrapper, hook (Scheduler)

- [x] Non-guard files (`pf-coder`): `.agents/catalog.yaml`, the orchestrator roster, `.agents/shared/runtime-boundaries.md`, and the canonical role body `.agents/roles/<name>.md` (Bash only, no Edit or Write; it carries the stop rule of criterion 13: when blocked or when the wrapper rejects an operation, stop and report, never retry through another path). Nothing under `.claude/hooks`, `.claude/agents` or `scripts/sync-agents.py` is `pf-coder` work. (2026-12-21, pf-base #140)
- [x] [OP] (2026-12-21, pf-base #140; the session-wide deny for other agent types is enforced by `coder_guard.py` and `readonly_bash.py`, not by a `settings.json` entry; the Read-deny rules are in `settings.json`) Guard files, applied by the owner or by the main session after the owner opens the guard for this step: the agent adapter in `.claude/agents`; the wrapper entry point (separate from the `IMP-053` one, hard-coded configuration and verb allowlist), which lives under `.claude/hooks` next to the `IMP-053` wrapper; the new hook scoped to this `agent_type` and fail-closed, with its tests; the session-wide deny of calling the wrapper by any other agent type in `.claude/settings.json`; the Read-deny rule for the configuration and credential files; and the `scripts/sync-agents.py` per-runtime exclusion (no Code Puppy output).
- [x] [OP] (2026-12-21, pf-base #140) `GUARD_FILES` (`coder_guard.py`): it is a regex over `.claude/hooks` and `.claude/agents`, so the adapter, the hook, the wrapper and the tests are already covered; add only the canonical `.agents/roles/<name>.md` by name. The literal-name block for the wrapper in `coder_guard.py` is not needed because the wrapper path (under `.claude/hooks`) is covered by the regex; keep or add it only if the wrapper is placed outside `.claude/hooks`.
- [ ] Partly done (2026-12-21, pf-base #140): all of this is in the wrapper EXCEPT the fixed interpreter and the separate effective-account check (recorded in its docstring as deliberate reductions); `ACCOUNT_SHA256` was pinned by the owner (2026-12-21, pf-base #141) and the private jobs and integrity files exist. Wrapper rules (implemented in the [OP] wrapper above): exact argument-shape allowlist; empty environment with fixed PATH, fixed absolute `gcloud` path and fixed interpreter; a named `gcloud` configuration in the default configuration directory (no second directory, no copy), selected with `CLOUDSDK_ACTIVE_CONFIG_NAME` set by the wrapper itself (not `CLOUDSDK_CONFIG`), with a property allowlist; impersonated account pinned (the wrapper reads the account email from the configuration and compares its hash with a hash constant in code) and the impersonation flag in argv on every call; effective-account check; exact (alias to name and location) pairs, never a prefix, the non-PF runner job excluded; wrapper integrity against a hash held outside the workspace; no retry; output format fixed with redaction; an append-only local invocation log.
- [x] (2026-12-21, pf-base #140) `RunJob` state file: 0600, outside the workspace, with a lock, written before the call; corrupt means refuse; a timeout counts as an attempt and reports "outcome unknown"; only the owner resets it.
- [ ] [OP] `gcloud` added to `SECRET_DIRS` of the read-only hook, with a live probe. Partly done (2026-12-21, pf-base #140): the entry is in `readonly_bash.py`; the live probe is missing.
- [x] [OP] A dispatch entry for the new agent type, and the drift test. The new agent is not read-only, so it does not join the `READ_ONLY_AGENTS` set. (2026-12-21, pf-base #140)
- [ ] (2026-12-21: partly done, see the end of this item) [OP] Operator guard for `permission_mode` (D21-1, D21-4: normal mode only; the agent is unusable in the owner's usual auto sessions and the owner starts a normal-mode session for operations): deny unless the default mode (deny when the field is missing), `ask` showing verb, job alias and location; every operation needs an owner-quoted command naming alias and verb (D21-3); post-state check with `scheduler-jobs-describe` only (fixed fields), never `logs-read`, through the `IMP-053` read agent (see step 2 for its prerequisite). Probe that the payload carries `permission_mode` inside a subagent. Partly done (2026-12-21, pf-base #140): the hook denies unless the mode is `default` (missing denies) and asks with verb, alias, job and location, with unit tests; owner-reported live run of 2026-12-21: operations passed the guard from inside a subagent in normal mode, so the payload carries `permission_mode` there; the first attempt in auto mode was refused by the orchestrator itself; and a confirmation prompt appeared before each operation (pause, resume), so the `ask` is honored for the operator subagent in normal mode. Not evidenced live and still open: the prompt's fields (verb, alias, job, location; not recorded) and the owner-quoted-command rule (D21-3). The item stays unchecked for that reason. Behavior in auto or bypass modes is not probed by design (the agent is unusable there). The post-state check ran through the read agent on the probe job (see step 5; it needs the real job name plus `--location`).
- Exit: guard-file edits applied under [OP]; unit tests pass; every hook probed live with each agent type; an expired or removed binding fails closed with no fallback.

### Step 5: Scheduler probes [OP]

- [x] (2026-12-21, owner-created and paused; a `probe` alias added to the private jobs file; removal at close-out is still open, see the close-out item) Throwaway probe job [OP]: the role has no `CreateJob`, so the owner creates it with their own credential before the probes: a Scheduler job paused at creation, with a harmless target that is not a PF endpoint and carries no PF OIDC identity, named with a distinct alias such as `probe`. The alias lives in the private jobs file (no wrapper edit) for the probe period only and is removed again at close-out. The on-purpose pause and resume (criterion 10: at least 2 each) and the criterion 1 and 6 probes run on this job, so missed runs of a real PF job are never caused on purpose. The owner deletes the probe job with their own credential afterwards and the alias leaves the allowlist (checked at close-out). The 10 `RunJob` of criterion 10 are real operations on the hard-coded PF jobs, not probe runs. Recorded choice (2026-12-21): throwaway probe job, not real PF jobs; the project already holds a non-PF job that stays excluded.
- [x] (lifecycle alias only; 2026-12-21) Before the first live `RunJob`: idempotency of each hard-coded target checked, or the owner's acceptance recorded. Partly checked (2026-12-21, from records, not live): for the one real alias in the private jobs file, the weekly Cloud Run lifecycle audit (`IMP-020`, `records/IMP-020-scheduled-cloud-run-lifecycle-audit/implementation-decision.md` and `recommendation.md`), the Scheduler job triggers an on-demand Cloud Run Job whose service account holds read-only Cloud Run and Artifact Registry permissions only (no `run.admin`, no Artifact Registry delete, no IAM mutation, no Secret Manager values); the audit is read-only and writes a sanitized report to an approved destination; health checks use public Gateway URLs; deletion is a separate manually approved workflow. Consequence: a repeated `run` changes no PF state; it produces one more audit execution, report and log entries, and a small Cloud Run Job and Scheduler cost. Limits: that record is the design decision (its brief status is "implemented; observation pending"); the deployed job's actual permissions and report destination were not inspected live; and how repeated reports accumulate at the report destination was not checked. The other candidate (the hourly user-service outbox job) is not in the private jobs file, so it stays out until its own check. Owner acceptance recorded 2026-12-21 (owner-reported, in answer to whether he accepts that each run of the weekly lifecycle audit alias adds one more audit report and a small cost: "De acuerdo con el informe de más"). The acceptance applies to the lifecycle alias only: the probe alias needs none for pause/resume, and the outbox job is not in the private jobs file and needs its own check or acceptance before it is added. The "from records, not a live check" limits above still hold.
- [ ] Partly done (2026-12-21, owner-reported: a `pause` with an alias outside the list was refused by the hook before asking, "alias not in the fixed list"; the agent stopped with no retry and nothing changed in the cloud; the rejection half is proven live). A second attempt (2026-12-21, owner-reported) pasted `Ejecuta con pf-cloud-operator:` followed by a raw `gcloud` Scheduler list command for a region to the orchestrator in a normal-mode session; the orchestrator itself declined to launch the operator (it only pauses, resumes or runs listed jobs through its wrapper, a raw `gcloud` would be rejected by its hook, and a list is a read that belongs to `pf-cloud-reader`). That attempt was refused at the orchestrator layer, so the control that acted was the orchestrator's own judgment, not the hook. Still open: the hook-level blocked-call half, e.g. a call the hook denies for a reason other than the alias list, still needs a live check. The alias-rejection half was itself a hook deny ("operator wrapper refused before asking") followed by a stop, which already shows hook deny then stop for that case. Stop-rule probe (criterion 13): a wrapper rejection (an alias outside the list) and a blocked call are shown to end with a stop and a report from the agent, with no second attempt through another path.
- [ ] Partly exercised 2026-12-21 on the probe job (owner-reported; none of the criteria below is marked met): the read agent's account got `roles/cloudscheduler.viewer` (unconditional, because the project policy has conditional bindings and "None" was chosen) and the operator account holds only its custom role; `pause`, `resume`, then a second round, each read back by `pf-cloud-reader` `scheduler-jobs-describe` (PAUSED, ENABLED, final PAUSED; the intermediate resume of round 2 was not read), counts 3 pause and 2 resume; lesson: the reader takes the real job name plus `--location`, never the operator alias. The per-operation confirmation prompt appeared before each pause and resume (owner, normal mode; fields shown not recorded). Still open: `RunJob` (the 10 real `RunJob` operations, owner-run in normal mode, remain; the idempotency acceptance for the lifecycle alias is recorded in step 5, so it is no longer the blocker), the `gcloud` `SECRET_DIRS` live probe, the `GenerateAccessToken` log follow-up, the 30-day period, probe-job removal. Acceptance criteria still to be evidenced (none marked met): 1 (Scheduler), 2, 3, 4, 5, 6, 7, 8, 11 (Scheduler part), 12, 13, and 15 (including the non-PF runner job refusal). Criterion 16 is covered by the validation checklist below.
- Exit: sanitized transcript recorded here.

### Step 6: API Gateway wrapper (DEFERRED out of 1a, own intake after `IMP-043`; kept for reference)

- [ ] Wrapper rules for the gateway class: the spec read by the wrapper itself from a fixed path at an owner-quoted SHA (shown in the confirmation prompt), written to a fresh 0700 temporary directory and deleted afterwards; the config ID generated by the wrapper; the backend account read from the active config at run time; the `IMP-043` drift check and the content check before creating a config; the active config ID recorded before every update; never allowed: API or gateway creation and deletion, config deletion, gateway IAM bindings, `--flags-file`, `@file` values, `--grpc-files`, `--labels`, `--verbosity`, `--log-http`, and `--async`; synchronous wait with a timeout and no retry.
- [ ] [OP] The matching guard-file edits and hook tests.
- Exit: unit tests pass; the content check rejects a spec whose backend address is not the proxy.

### Step 7: API Gateway probes [OP] (DEFERRED out of 1a, including the gateway probe)

- [ ] Acceptance criteria 1 (gateway), 2, 6 (gateway rollback to the recorded config ID), 11 (gateway part), and 14.
- Exit: sanitized transcript recorded here.

### Step 8: acceptance and close-out

- [ ] 30-day acceptance period (criterion 10): at least 10 `RunJob`, and at least 2 pause and 2 resume exercised on purpose (D21-2), the owner ran none by hand; attested by the owner and checked against the local invocation log (owner-as-caller cannot be separated from a bypass).
- [ ] Docs checklist: `workflow.md` (when the agent is used; Cloud Shell remains the fallback; the operations that stay in Cloud Shell; a resume can undo a pause the owner made during an incident), `.agents/shared/runtime-boundaries.md`, `.agents/roles/pf-orchestrator.md` ("Evidence and access"), `docs/agents/hardening-status.md`, and one line on the `IMP-029` contract (control plane only, never in `workload_policy`, never holding invoke, never sending `X-PF-*`).
- [ ] Remove the probe job and its allowlist alias (step 5); update the coordination Issue; the owner records the acceptance.

## Rollout and rollback

Rollout follows the step order: decisions and pre-gate checks, the owner creates the identity with a policy snapshot, the `pf-base` agent and Scheduler probes, then the 30-day acceptance. The gateway wrapper is out of 1a. Sessions restart to load new definitions.

Rollback: revert the `pf-base` pull request (the hook suite must pass on the reverted tree); remove the owner's token-creator binding, then the role bindings, then the custom role and the service account; turn off the Data Access setting; delete the named `gcloud` configuration and the `RunJob` state file; restart sessions. A paused job is never resumed automatically: the owner checks job state. No data changes. Check each reverse step against the IAM snapshot.

## Validation checklist

- [ ] Criterion 16: `pf-base` hook tests pass on the new tree and on the reverted tree.
- [ ] Criterion 16: `python3 scripts/sync-agents.py` output consistent; no Code Puppy output for this agent.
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
- 2026-12-21: Scheduler pre-gate run three times (condition by ID, by number, project-wide control). Cloud Scheduler does not appear to evaluate `resource.name` conditions (an inference); the owner accepted a project-wide grant limited by the wrapper (D21-5, option A). The default-ADC check was decided the same day: not narrowed, residual accepted. Next: the recommendation for slice 1a.
- 2026-12-21: three gate reviews (recommendation section 9) and owner decisions D21-1 to D21-3 applied: scope and effort set to the Scheduler-only 1a, steps 6 and 7 deferred, `IMP-054` recorded as released 2026-12-20, `IMP-043` not needed for 1a, D21-5 answered, step 2 one project-wide role, and new steps in 2, 4 and 5. Approved remains pending.
- 2026-12-21: independent review fixes applied: D21-4 (normal mode only) recorded; guard files (adapter, wrapper, hook, `scripts/sync-agents.py`) moved to [OP] and `GUARD_FILES` wording corrected; `CLOUDSDK_ACTIVE_CONFIG_NAME` replaces `CLOUDSDK_CONFIG`; throwaway probe job step added; stop-rule probe added; read-agent `jobs.get` prerequisite added; decision ids switched to `D20-n` and `D21-n`.
- 2026-12-21: step 2 (IAM identity) applied by the owner with the owner-run script and verified by the script's own checks (brief, "Step 2 applied"). D20-8 adjusted (owner decision A): the audit config is on the whole IAM service, cost not measured, capture of token generation not verified; both added as follow-ups to step 2. Approved remains pending.
- 2026-12-21: the owner approved slice 1a only (conversation, "Aprueba"), with the conditions open in `recommendation.md` section 7; the `Approved:` lines of the brief and the plan are set. This supersedes the "Approved remains pending" in the entries above. Slice 1b and the API Gateway class are not approved.
- 2026-12-21: process notes (script revisions, real `gcloud` texts, policy version 3) are kept in the brief, section "Process notes".

## Prerequisites update (2026-12-18; status refreshed 2026-12-21)

`IMP-053` was accepted and closed. For this item that settles the "`IMP-053` accepted" prerequisite and the unknown-agent fail-closed check of step 3. As of 2026-12-21: `IMP-054` was released on 2026-12-20, `IMP-043` is not needed for 1a (the API Gateway class is deferred), the Scheduler pre-gate checks were run (2026-12-20 and 2026-12-21), and the owner answered every open decision (D20-2 to D20-10, D21-1 to D21-5). The facts below date from 2026-12-18; listing every token-creator and `serviceAccountUser` holder remains part of the step 2 policy snapshot. Facts from `IMP-053` to use when this item restarts its intake:

- The read agent exists (`pf-cloud-reader`, with a token the owner mints for under 55 minutes) and can confirm Cloud Run, Scheduler and IAM state after an operation; Scheduler job logs are readable through its own log view.
- A project-level `roles/iam.serviceAccountTokenCreator` held by a Firebase admin service account, which let it mint tokens for any service account in the project, was removed on 2026-12-18. The kill switch of this item (the owner's token-creator binding on its dedicated account) must be re-checked against the current IAM policy: pre-gate check 3 should list every holder of token-creator and `serviceAccountUser` first.
- This item needs its own wrapper, hook rule and agent type; the `IMP-053` ones are not reused (`pf_cloud_read.py` allows reads only).

## Probe transcript

(empty; recorded by steps 5 and 7)
