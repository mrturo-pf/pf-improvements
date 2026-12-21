# Recommendation: cloud operator agent (slice 1a, Cloud Scheduler)

Date: 2026-12-21

Status: draft, reviewed by the three gates on 2026-12-21 (section 9). Approved by the owner on 2026-12-21 (conversation, "Aprueba") for slice 1a only, with the conditions still open in section 7; the gate reviews (section 9) are verdicts, not approvals. Gate status: reviewed; conditions applied in the record; owner approved 2026-12-21.

Decision ids: `D20-n` for the owner decisions of 2026-12-20 and `D21-n` for those of 2026-12-21, as in the brief.

Level: L

Brief: [`brief.md`](brief.md) (`Approved: 2026-12-21`). Plan: [`plan.md`](plan.md) (`Approved: 2026-12-21`).

Scope of this recommendation: slice 1a only, reduced by the owner on 2026-12-20 to Cloud Scheduler `pause`, `resume` and `RunJob`. The API Gateway class, slice 1b (Cloud Run) and Neon are not decided here (section 6).

Labels: **[V]** verified in a record (cited by section). **[I]** inferred. **[U]** unknown, or not checkable offline. This draft was written from `brief.md` and `plan.md` only. No live probe, no cloud read and no hook or code file was read for it, so statements about hook and wrapper internals are design intent [I], not verified behaviour.

## 1. Decision

Build one new agent, separate from the read-only `pf-cloud-reader`, that runs mutating `gcloud` commands for three Scheduler verbs only: `pause`, `resume` and `RunJob`. It does this through a wrapper that is its only way to reach `gcloud`. No per-session token is minted by the owner.

Design [V brief, "Design decisions" and "Owner decisions recorded"]:

- **Identity:** a dedicated service account with one custom role (pause, resume, `RunJob`; no `jobs.update`, no `setIamPolicy`, no deletions, no Secret Manager). The owner's own credential impersonates it, through the owner's token-creator binding on that account only.
- **Credential source (D20-2, option b):** a named `gcloud` configuration in the default configuration directory, selected by the wrapper with `CLOUDSDK_ACTIVE_CONFIG_NAME` (no second directory, no `CLOUDSDK_CONFIG`). No second login and no copy of a refresh token.
- **Wrapper entry point:** a second wrapper, never a runtime selector on the `IMP-053` one, which is not edited. It has a hard-coded configuration and an exact argument-shape allowlist for the three verbs (not a flag blocklist). Targets are exact (alias to job name and location) pairs, never a prefix and never a free argument; the non-PF runner job is not in the list. It starts from an empty environment with a fixed PATH and a fixed absolute `gcloud` path (the read wrapper's lookup is not copied), selects a named `gcloud` configuration through a `CLOUDSDK_ACTIVE_CONFIG_NAME` the wrapper sets itself (in the default configuration directory), and allows only a property allowlist in that configuration. The impersonated account is pinned: the wrapper reads the account email from its configuration and compares the hash of that email with a hash constant in code. The wrapper builds argv with the impersonation flag on every call and checks the effective account before mutating. It never retries and prints a fixed, redacted output format [I: design intent].
- **Wrapper integrity:** the wrapper is checked against a hash held outside the workspace before it runs; a mismatch refuses.
- **Hook:** scoped to this agent type and fail-closed. It allows only an exact whole-line wrapper call and rejects every other `gcloud` form and every environment prefix. `GUARD_FILES` is a regex over `.claude/hooks` and `.claude/agents`, so the adapter, the hook, the wrapper (which lives under `.claude/hooks`) and their tests are already covered; only the canonical `.agents/roles/<name>.md` is added by name, and no literal-name block in `coder_guard.py` is needed unless the wrapper is placed outside `.claude/hooks`. The adapter, the wrapper, the hook, `.claude/settings.json` and `scripts/sync-agents.py` are guard files, so they are [OP] steps (owner, or the main session after the owner opens the guard), not `pf-coder` work. The session-wide deny of the wrapper for every other agent type depends on the unknown-agent fail-closed fix that `IMP-053` landed and probed [V plan step 3]. `gcloud` is added to `SECRET_DIRS` of the read-only hook, with a live probe.
- **`RunJob` limit (D20-9):** a minimum interval of 5 minutes and a job never taken as a free argument. Interval state: a 0600 file outside the workspace, under a lock, written before the call; a corrupt or unreadable file means refuse; a timeout counts as an attempt and is reported as "outcome unknown"; only the owner resets it.
- **Permission mode (D20-7, D21-1, D21-4):** normal mode is enforced, not assumed. The operator's guard denies the wrapper line unless the hook payload `permission_mode` is the default mode (deny when the field is missing) and otherwise returns `ask` showing the verb, the job alias and the location. The plan's step-4 probe must confirm the payload carries `permission_mode` inside a subagent. The owner ACCEPTED on 2026-12-21 (D21-4) that the agent works only in normal permission mode, not in auto-mode sessions, and re-accepts the consequence: the agent is unusable in the owner's usual auto sessions, and the owner starts a normal-mode session for operations.
- **Per-operation authority (D21-3):** every operation requires an owner-quoted command naming the job alias and the verb (as `pf-git`), verified afterwards with `scheduler-jobs-describe` only (fixed fields), never with `logs-read`.
- **Audit (D20-8):** Data Access logs on the IAM service (the whole service; capture of token generation not verified; see the brief, "Adjustment to D20-8") enabled so the human who triggered an operation is attributed; the cost is measured in Billing with the log view named, and the setting is turned off if it is not small. The wrapper also keeps an append-only local invocation log. The owner is the caller of the impersonation, so the logs cannot separate a bypass from the owner acting; this is stated in criteria 5 and 10.
- **Verification:** `scheduler-jobs-describe` with fixed fields, after every operation (D21-3), by the `IMP-053` read agent. Its service account must hold `cloudscheduler.jobs.get` (the operator role must not), the owner mints its token for each check, and the fixed-field describe is not verified to be implemented yet: it is an open step (plan step 2 and section 7).
- **Kill switch limits:** it works only for the wrapper path. A misbehaving agent is stopped by removing the agent and its hook entry. IAM propagation has a delay. Nothing auto-resumes a paused job.
- **Code Puppy:** no generated adapter until enforcement exists there (same rule as `IMP-053` and `IMP-054`).

## 2. Evidence from the pre-gate

Three runs of the owner-run script, sanitized, each torn down with 0 leftovers and 0 unknown checks [V brief, "Scheduler pre-gate results"]:

- **Jobs in the project:** 3, of which 2 carry the `pf-` prefix and 1 is not PF (the external runner job).
- **Token creation:** the owner does not hold `getAccessToken` on a fresh service account without a binding (two consecutive explicit denials). The token-creator binding is required, so it works as the kill switch and criterion 4 is reachable.
- **Data Access logs:** none configured for token creation. The owner can edit the project IAM policy, so enabling is feasible. Cost not measured yet.
- **Condition on `resource.name`:** IAM accepts it by project ID and by project number, but the allowed job was denied on resume, run and pause in both runs, and the second job was denied too. Cloud Scheduler does not appear to evaluate it for job isolation [I]: an inference from two tries (ID and number) plus a control run that proved the harness, not a documented provider statement.
- **Control run** (project-wide grant, no condition, typed confirmation): both jobs passed resume, run and pause, and `testIamPermissions` returned the three permissions. The harness works, so the failure was the condition.
- **Caveat on criterion 2:** the `update` probe was denied in every run, but the role has no `jobs.get`, so that denial is not evidence. The evidence is the role's permission list and `testIamPermissions`.

Consequence: **IAM cannot isolate one Scheduler job. The per-job limit lives in the wrapper**, not in the provider. The service account's role bounds the verbs, not the targets.

## 3. Risk acceptance per class

| Class | Included | Risk accepted by the owner (recorded in the brief) | Control |
| --- | --- | --- | --- |
| Scheduler `pause` and `resume` | yes | Project-wide grant (D21-5, option A, 2026-12-21). A wrapper bypass could pause the non-PF runner job; runs missed while paused are not replayed [U] | Wrapper job-name allowlist; read agent confirms the state; `resume` reverses `pause` |
| Scheduler `RunJob` | yes | Same grant. A replayed workload call through the gateway with real target side effects; idempotency of the targets is unverified [U] | Hard-coded job names; 5 minute minimum interval; no retry; the agent never sees the job's OIDC token; target fixed because there is no `jobs.update` |
| Scheduler `UpdateJob`, `CreateJob`, `DeleteJob` | no | Not accepted | Not in the role; not in the wrapper |
| API Gateway, Cloud Run, IAM, API keys, Secret Manager, Neon | no | Not accepted here | Separate intake per class (section 6) |

**Residual risk, re-accepted in writing by the owner on 2026-12-20 (D20-3), wording unchanged [V]; the default-ADC part was decided on 2026-12-21 (not narrowed, residual accepted):**

- Impersonation uses the owner's own credential, so the role bounds only calls that go through the wrapper's allowlist.
- A bypass of the wrapper or the hook acts with the owner's permissions, which are broader than the role. This is a higher risk class than the `IMP-053` one-hour service-account token.
- The machine as a whole is not protected: the default ADC read by another program, an editable configuration directory, a session started without hooks, and Code Puppy stay open. Hooks are best-effort. Only moving the credential off the machine closes them (the GitHub Actions alternative, section 4).
- For this slice the extra reach of a bypass over the owner's existing power is small: the owner's credential can already pause or run any job, including the non-PF one.

## 4. Alternatives considered and cost

Cost: **$0 recurring** (a service account and a custom role). Data Access logs on the IAM service (the whole service; capture of token generation not verified) may add a small logging cost, not measured [U]. Effort: the owner cut 1a to the Scheduler part, about 1.5 to 3 days of engineering [V brief, D20-4], plus owner time for IAM setup and live probes (the brief's earlier estimate was about 1 hour of setup and 2 to 3 hours of probes, API Gateway part included [I]).

| Alternative | Verdict |
| --- | --- |
| **Manual Cloud Shell scripts run by the owner (status quo)** | Stays the fallback while the agent does not exist, and for every operation outside the allowlist. The owner declined it as the main path on 2026-12-14. Cheapest. |
| Owner-minted per-session token | Declined by the owner; impersonation replaces it. |
| Second `gcloud auth login` in a dedicated directory (D20-2, option a) | Rejected by D20-2: a second copy of a broad refresh token. |
| Per-job isolation by IAM condition on `resource.name` | Not available as far as the pre-gate shows: Cloud Scheduler does not appear to evaluate it (section 2, an inference). |
| GitHub Actions executes with a protected-environment approval and workload identity | Binds approved to executed and keeps no credential on the machine, so it is the only option that closes the machine-wide residual. Not chosen by the owner. It is the safer alternative if the residual becomes unacceptable. |

## 5. Slice 1a (Scheduler) acceptance criteria that apply

From the brief's starting set [V]. The API Gateway parts are out.

1. Each permitted verb is applied on a probe job and the `IMP-053` read agent confirms the state afterwards (job state only).
2. The evidence that no verb outside the slice is available is the sanitized role permission list plus a `testIamPermissions` call asking for `jobs.update`, `jobs.delete` and `setIamPolicy` and getting none. A live denial is not used (the `jobs.get` artifact, section 2).
3. Every bypass is rejected by the hook, probed live for each agent type including an unknown type and the main thread: the wrapper called by another agent type, direct or absolute-path `gcloud`, inline environment variables, inherited `CLOUDSDK_*`, proxy and CA variables, an effective account that is not the dedicated one, `config set`, `--flags-file`, abbreviated flags, argument injection, and `python3 -c` for this agent.
4. With the kill switch applied (the owner's token-creator binding removed, per pre-gate check 3), the agent fails closed with no fallback credential.
5. Every executed operation has a sanitized audit entry with the service account as caller (the owner reads the Admin Activity entries), and an entry in the append-only local invocation log. Because the owner is the caller of the impersonation, these entries cannot separate a bypass from the owner acting; the criterion does not claim that.
6. The reverse of each verb is exercised once on the throwaway probe job (plan step 5).
7. Invoke holders on every PF service show the new identity absent (never in `workload_policy`, no Cloud Run invoke).
8. A scan of repositories, records and probe transcripts finds no account ID, project ID, service-account email, token or connection string.
9. `workflow.md` states when the agent is used, that Cloud Shell remains the fallback, and which operations stay in Cloud Shell.
10. A named 30-day acceptance period with at least 10 `RunJob` operations (real PF jobs) and at least 2 pause and 2 resume exercised on purpose on the throwaway probe job (D21-2; the 90-day history had no pause or resume, so these are exercised deliberately), the owner ran none of them by hand. Attested by the owner; the logs cannot separate the agent from the owner acting as caller, so the check is the local invocation log plus the owner's attestation, not an absence of owner-as-caller entries.
11. Scheduler part only: the custom role's permissions are listed in sanitized form with no `setIamPolicy`, `cloudscheduler.jobs.update` or deletions; a Read-deny probe on the configuration and credential files; and a recorded acceptance that the grant is project-wide (D21-5), in place of the second-job probe.
12. The confirmation prompt is probed live in normal mode (D20-7, D21-4: the only supported mode), including that the hook payload carries `permission_mode` inside a subagent and that a non-default or missing value is denied. If it is not honored, the record states there is no per-command human check and the owner re-accepts that.
13. Stop rule: when blocked or when the wrapper rejects an operation, the agent stops and reports, with no other path (plan step 4 role body, step 5 probe).
15. The wrapper refuses a `RunJob` inside the 5 minute interval, a corrupt state file, a job name outside the hard-coded list, and the non-PF runner job (refusal probe).
16. The hook suite passes on the new tree and on the reverted tree; `scripts/sync-agents.py` produces no Code Puppy output for this agent (plan validation checklist).

Criterion 14 (`IMP-043` drift check on gateway apply) is out of 1a.

## 6. Out of scope for this recommendation

- **API Gateway:** separate slice with its own intake, after `IMP-043` has a procedure (D20-4). Plan steps 6 and 7 are not part of 1a.
- **Slice 1b (Cloud Run):** waits for `IMP-048` and `IMP-036` (D20-10) and has its own intake.
- **Neon (slice 2), IAM policy writes, IAM objects and API keys, Secret Manager writes, Scheduler `UpdateJob`/`CreateJob`/`DeleteJob`.**
- The per-job condition is not retried: the project-wide grant stands unless a later check shows Scheduler supports per-job IAM.

## 7. Still open

- **Default ADC: decided 2026-12-21, not narrowed, residual accepted.** The owner confirmed a default ADC file exists on the machine and decided not to revoke it nor to make it impersonate a limited account; the residual in section 3 (a program that reads the default ADC acts with the owner's permissions) is accepted as written. Not an open item; listed only so the status is the same everywhere.
- **Step 2 applied (2026-12-21):** the identity, the custom role and the bindings exist and were verified by the owner-run script's own checks (brief, "Step 2 applied"). Not an approval.
- **Data Access log cost and coverage (D20-8, adjusted 2026-12-21):** the service-level config for token creation was rejected by Google, so Data Access logs (`DATA_READ`, `DATA_WRITE`) are enabled on the whole IAM service. Cost not measured: the owner reads Billing 2026-12-24 to 2026-12-28, names the log view and turns it off if the cost is not small. Not verified: that it captures token generation events; check it in the step 5 live probes.
- **Read agent for the post-state check:** its service account must hold `cloudscheduler.jobs.get` (the operator role must not), the owner mints its token for each check, and the fixed-field `scheduler-jobs-describe` is not verified as implemented; settle before the probes (plan step 2).
- **Throwaway probe job:** the owner creates it, it is added to the wrapper allowlist for the probe period only, and both are removed at close-out (plan step 5); the on-purpose pauses and resumes run there, the 10 `RunJob` are real operations on PF jobs.
- **Guard-file steps:** the adapter, wrapper, hook, `.claude/settings.json` and `scripts/sync-agents.py` are [OP] steps (plan step 4), not yet applied.
- **Idempotency of each hard-coded `RunJob` target:** checked, or the owner's acceptance recorded, before the first live `RunJob`; whether missed runs are replayed stays unverified [U].
- **`resume` after an incident pause:** `resume` would undo a pause the owner made during an incident. `workflow.md` must say that the owner confirms the job is not held for an incident before a resume.
- **Hook and wrapper details** (exact allowlist shapes, whether a double `ask` prompt occurs in normal mode, `permission_mode` in a subagent payload) are probed in plan steps 4 and 5 [U].
- **Record drift:** settled. `IMP-054` was released on 2026-12-20, and `IMP-043` is not needed for 1a. The plan was updated on 2026-12-21.

## 8. Gate checklist

Gate status: **reviewed; conditions applied in the record; owner approved 2026-12-21** (section 9). The boxes below are the questions the gates were asked; their conditions are applied in sections 1, 5 and 7 and in the plan, and the items still open are listed in section 7. The owner approved on 2026-12-21 (conversation, "Aprueba"), slice 1a only.

**Product (`pf-product-owner`):**

- [ ] Is a Scheduler-only 1a (about 1.5 to 3 days) worth it, given the 90-day history of about 66 `RunJob` and no pause or resume (the owner already overrode the product threshold on 2026-12-15)?
- [ ] Is the Queue rank 7 position still right?
- [ ] Is the N for criterion 10 acceptable, and does the fallback to the manual flow stay documented?
- [ ] Is the owner's written re-acceptance of the residual (D20-3) and of the project-wide grant (D21-5) enough, or does it need a new line in the recommendation's approval?

**Technical (`pf-tech-lead`, with `pf-security-reviewer`):**

- [ ] Wrapper plus hook plus `GUARD_FILES` design as in section 1, with a second wrapper never selected at runtime.
- [ ] Is a wrapper-only per-job limit, with a project-wide role, acceptable for `pause`, `resume` and `RunJob`?
- [ ] Does the impersonation flag plus effective-account check close the bypass for this agent's own Bash, and is the machine-wide residual acceptable?
- [ ] Is normal permission mode plus the per-command `ask` enough, and how is it probed in a subagent (hardening-status item 9)?
- [ ] Data Access logs on the IAM service (the whole service; capture of token generation not verified): keep them on, and which log view the read agent uses to attribute the human?
- [ ] 5 minute `RunJob` interval measured against the last attempt time: where is that attempt time read, and does it survive a wrapper restart?
- [ ] Order against `IMP-054` (shared `pf-base` files) before step 4 (`IMP-054` released 2026-12-20); the default ADC is decided 2026-12-21 (not narrowed, residual accepted).

## 9. Gate reviews and owner decisions (2026-12-21)

Gate reviews of this draft, dated 2026-12-21: product (`pf-product-owner`), technical (`pf-tech-lead`) and security (`pf-security-reviewer`). Verdicts: product APPROVED WITH CONDITIONS; technical APPROVED WITH CONDITIONS; security FINDINGS (no Critical or High; Medium M1 to M6, Low L1 to L6). None of them is an approval; the owner approved separately on 2026-12-21 (conversation, "Aprueba"), recorded in the `Approved:` lines. Gate status: reviewed; conditions applied in the record; owner approved 2026-12-21.

Conditions applied to the record (details in sections 1, 5, 7 and the plan):

- Stale `GUARD_FILES` wording corrected (a regex over `.claude/hooks` and `.claude/agents`; only the canonical role file is added by name; the wrapper under `.claude/hooks` is covered by the regex, so no literal-name block is needed unless it is placed elsewhere).
- Fixed absolute `gcloud` path and fixed PATH; impersonated account pinned by a hash constant; argv built with the impersonation flag on every call; wrapper integrity hash held outside the workspace.
- `RunJob` interval state specified; exact alias pairs, never a prefix; non-PF runner job excluded and probed (criterion 15).
- Append-only local invocation log; owner-as-caller limit stated (criteria 5 and 10); kill-switch limits stated.
- Criteria 2 and 3 reworded; the resume-undoes-an-incident-pause case goes to `workflow.md`; idempotency of each target checked or accepted before the first live `RunJob`; the default ADC is decided 2026-12-21 (not narrowed, residual accepted).

### Owner decisions of 2026-12-21 (D21-1 to D21-5)

- D21-1 Enforce normal mode: the guard denies the wrapper line unless `permission_mode` is the default mode (deny when missing) and returns `ask` with verb, job alias and location; the step-4 probe confirms the field inside a subagent.
- D21-2 Criterion 10 N: at least 10 `RunJob` over 30 days, and at least 2 pause and 2 resume exercised on purpose.
- D21-3 Every operation needs an owner-quoted command naming job alias and verb (as `pf-git`), verified afterwards with `scheduler-jobs-describe` only (fixed fields), never `logs-read`.
- D21-4 The owner ACCEPTS that the operator agent works only in normal permission mode, not in auto-mode sessions: the guard denies the wrapper unless `permission_mode` is the default mode (deny when missing), and the owner re-accepts that consequence. Consequence: the agent is unusable in the owner's usual auto sessions; the owner starts a normal-mode session for operations.
- D21-5 Project-wide grant accepted (option A).

---

What was not checked: any hook, wrapper, settings or role file, `workflow.md`, `hardening-status.md`, the IMP-053 and IMP-054 records beyond the IMP-054 recommendation format, and any live behaviour. Risk the owner should know: the per-job limit rests entirely on the wrapper and the hook, and a bypass acts with the owner's full permissions.
