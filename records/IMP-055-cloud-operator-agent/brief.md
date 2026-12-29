# Brief: cloud operator agent

Date: 2026-12-14

Status: approved 2026-12-21 for slice 1a only (Scheduler pause, resume, RunJob); history: intake round 4 (2026-12-15) returned APPROVE WITH CONDITIONS to rank slice 1a only; the owner set its position at Queue rank 7, after `IMP-043` and before `IMP-045` (2026-12-15); slice 1b is not ranked. Superseded for slice 1a (2026-12-21): all open decisions are answered (D20-2 to D20-10, D21-1 to D21-5, see "Owner decisions recorded"); 1a is cut to Cloud Scheduler `pause`, `resume` and `RunJob`; gate status: reviewed; conditions applied in the record; owner approved 2026-12-21 (see `recommendation.md`)

Decision ids: the owner decisions are cited by date-prefixed ids to stop numbering collisions: `D20-n` for the 2026-12-20 list and `D21-n` for the 2026-12-21 list (the old numbers 1 to 10 of "Open owner decisions" keep their number as `n`). Wherever this record says "slice 1a" below the 2026-12-21 cut applies: sections written before it describe the gateway-inclusive 1a and are marked "Superseded for slice 1a (2026-12-21)" or "deferred".

Level: L

Scope: A dedicated agent performs mutating GCP operations with `gcloud` through a pinned configuration that impersonates a dedicated, narrowly scoped service account, so the owner no longer runs each cloud change by hand. Neon is a later slice.

Related artifacts: `plan.md`; `records/IMP-053-cloud-read-agent/brief.md` (the read-only agent; its wrapper pattern and post-state verification are reused, not its wrapper); `records/IMP-054-git-operations-agent/brief.md` (same pf-base files, serialized); `workflow.md` (Cloud Shell scripts section, the current manual flow and fallback)

Approved: 2026-12-21 by the owner (conversation, "Aprueba"), slice 1a (Cloud Scheduler pause, resume, RunJob) only, with the conditions of the product, technical and security reviews recorded in `recommendation.md` (sections 7 and 9). Slice 1b and the API Gateway class are not approved.

Superseded-by: none

Type: security

## History

- 2026-12-14: registered as a mutating `cloud-operator-agent`; the first intake review (product DEFER, technical DEFER and REFRAME) recommended reframing it as reviewed scripts that the owner runs.
- 2026-12-14: the owner declined that reframing ("I do not want to run them by hand; an agent must do it") and chose a direct agent that uses the `gcloud` and `neonctl` CLIs, without a per-session token, accepting impersonation of a dedicated service account for GCP and Neon as a later slice. This brief restores the agent objective with those decisions.
- 2026-12-15 (UTC): the pre-gate 90-day count (`scripts/imp-055-gcp-01.sh`, read-only, sanitized) found 0 Scheduler pause or resume entries and 963 mutating Admin Activity entries by the owner's account (1,224 entries minus 261 `actAs` and `GetOperation`): IAM policy writes 27.1%, Cloud Run 17.3%, API Gateway 16.0%, IAM objects, API keys and enabled services 14.6%, other 9.6%, Cloud Scheduler 9.3% (`RunJob` 66, `UpdateJob` 12, `CreateJob` 8, `DeleteJob` 4), Secret Manager 6.0%. The count includes automated tooling that runs under the account, so it overstates manual work. Slice 1 as written covered 0%, below the product threshold (under about half means do not proceed as Level L). The owner decided to keep the agent anyway and to re-scope slice 1 to the classes actually used; this overrides that product threshold by an explicit owner decision.
- 2026-12-15 (UTC): a second read-only grouping of the same 90-day entries by client (user agent family, no identifiers stored) shows the activity is almost all direct `gcloud` by the owner: about 730 of 963 mutations via the `gcloud` client, about 34 via the browser console, the rest `curl`, other clients, and API Gateway tooling. Cloud Run (167; corrected 2026-12-21 from a stated 171, because 17.3% of 963 is 167 and the Operation classes table says 167; the raw count was not re-read) came almost entirely from `gcloud` (2 from another client), so it is not CI work; it is manual (or owner-run script) work. This answers the question of how much was manual: most of it.
- 2026-12-15: the owner accepted the proposed slice order: API Gateway and Scheduler first (the classes with the lowest exposure that the owner actually uses), then Cloud Run deploys, with IAM policy writes, IAM objects and API keys, and Secret Manager last or out.
- 2026-12-15: intake round 4 (product and technical) returned APPROVE WITH CONDITIONS to rank slice 1a only (proposed Queue rank 23, after `IMP-050`); slice 1b is not approved for ranking. Its conditions are applied below. The owner then set the position at Queue rank 7 (after `IMP-043`, before `IMP-045`).

## Objective

A dedicated agent runs mutating `gcloud` commands from an exact allowlist, through a wrapper that makes `gcloud` impersonate a dedicated service account (no per-session token to mint). The service account's custom role bounds only the calls that go through the wrapper's allowlist. Because impersonation is performed with the owner's own credential, the boundary is only as strong as the wrapper and the hook: a bypass acts with the owner's permissions, not the service account's (see Residual risk).

Success for slice 1a is measurable: the owner no longer runs Scheduler `RunJob` by hand, 66 of 963 historical mutations, 6.9% (about 22 a month). Superseded for slice 1a (2026-12-21): the earlier figure of about 25% (about 220 in 90 days) was for the gateway-inclusive scope (API Gateway config and gateway operations plus `RunJob`) and no longer applies; pause and resume have no history. No larger share is claimed.

## Non-objectives

- The agent never runs `gcloud` directly and never selects another identity; every call goes through the wrapper. Impersonation still uses the owner's credential underneath, which is why this is not a provider-enforced boundary (see Residual risk).
- No service-account key and no owner-minted per-session token.
- No `neonctl` and no Neon mutation in slice 1 (see Slices).
- No operation outside the allowlisted classes; the classes that cannot be bounded by IAM stay out until the intake decides otherwise (see Operation classes).
- No deploy approval and no merge: manual deployment approval stays with the owner (root `AGENTS.md`).
- No reuse of the runtime, deployer, or read-only identity; this is a separate service account.

## Affected repositories

`pf-base` (agent role, wrapper, hook, tests, runtime boundaries), `pf-improvements` (records, `workflow.md`), and `pf-db` for the Neon slice. The IAM identity and the owner's token-creator binding are created by the owner outside any repository.

## Slices

1. Slice 1, GCP only, in `pf-base` and IAM, after `IMP-053` is accepted and `IMP-054` is released, in this class order (each class needs its own pre-gate result, probe, rollback, and written risk acceptance):
   - 1a: Cloud Scheduler `pause`, `resume`, and `RunJob`. Superseded for slice 1a (2026-12-21): API Gateway config and gateway operations are excluded from 1a (D20-4); they become a separate slice with its own intake after `IMP-043` has a procedure.
   - 1b (not ranked; it needs its own intake round and is not added by editing this order): Cloud Run deploys, jobs, and revisions, only if the owner accepts that the agent performs a deploy (manual deployment approval stays with the owner under root `AGENTS.md`, so the agent would run only a deploy the owner has authorized in the same command) and the runtime-identity `actAs` exposure is accepted. It waits for `IMP-048` (scanned-image deploy) and `IMP-036` (per-resource deployer roles) and conflicts with "a merge is a deploy"; a smaller first class would be moving traffic back to an existing revision. Estimated at 2 to 3 days more (inferred).
   - Out of slice 1, each needing its own intake: IAM policy writes (`setIamPolicy`, with the unverified role-grant condition mitigation), IAM objects, API keys and enabled services, and Secret Manager version changes.
2. Slice 1 prerequisites besides `IMP-053` and `IMP-054`: `IMP-043` released for the API Gateway class only (it supplies the apply and rollback procedure, retention, naming, and the drift check; its plan is still placeholder checkboxes; not needed for 1a, 2026-12-21), and `IMP-029` released for the `RunJob` target surface (true as of the roadmap).
3. Slice 2, Neon: `neonctl` for control-plane operations (projects and branches), decided separately. Grants, roles, and migrations stay with `pf-db`. The agent's Neon API key cannot be narrowed as far as known (not verified for the owner's plan), so the boundary there is the hook and the wrapper only; slice 2 needs its own risk acceptance.

## Operation classes (to be selected by the owner; each needs its own risk acceptance)

Counts are the 90-day evidence above (963 mutations). Boundability comes from the technical review (GCP permission semantics, all unverified live; the pre-gate checks and a per-class probe must confirm each before the class is allowed).

| Class | 90-day share | Boundable by the service account's role? | Main residual exposure |
| --- | --- | --- | --- |
| Scheduler `pause` and `resume` (1a) | 0% | Yes, probably (separate permissions; per-job scoping unverified) | Missed runs are not replayed |
| Scheduler `RunJob` (force-run) (1a) | about 6.9% (66) | The permission is separate (`cloudscheduler.jobs.run`), but it triggers a workload call through the gateway with the job's OIDC identity | The target's side effects (IMP-029 surface); see the `RunJob` controls below |
| Scheduler `UpdateJob`, `CreateJob`, `DeleteJob` (excluded) | about 2.5% (24) | No: `cloudscheduler.jobs.update` also changes the target and OIDC | Retargeting the minted workload token |
| Cloud Run deploys, jobs, builds, revisions (1b) | 17.3% (167) | Partly: the role can be limited to named services, but a service update needs `actAs` on its runtime identity, which reaches secrets and the database | Running code as the runtime identity; manual deployment approval stays with the owner (root `AGENTS.md`) |
| API Gateway configs and gateways (deferred out of 1a, 2026-12-21; own intake) | 16.0% (154) | Probably, with resource-level bindings on named APIs and gateways (unverified); `iam.serviceAccounts.actAs` on the gateway's backend account is probably needed (unverified) | Changing the only production entry point. IAM cannot limit the content of the OpenAPI spec: a config that keeps the proxy audience but points the backend address elsewhere would send that URL a valid ID token for the proxy and forward users' JWTs. Only the wrapper protects this |
| Secret Manager versions (out of slice 1) | 6.0% (58) | Partly | Secret values are never read, but version changes can break or hijack services |
| IAM policy writes (`setIamPolicy`) (out of slice 1) | 27.1% (261) | No by plain IAM: the agent could grant itself access. A role granted with an IAM Condition limiting which roles can be granted is a possible mitigation, unverified | Privilege escalation to the owner's level |
| IAM objects, API keys, enabled services (out of slice 1) | 14.6% (141) | Mostly no (service accounts, keys, token-creator) | Credential creation |

- **`RunJob` controls (risk line):** the agent never sees the job's OIDC token and, without `jobs.update`, the target is fixed; the effect is replaying a workload call through the gateway at any time and rate, with real target side effects (idempotency unverified). The wrapper hard-codes the job names (never a free argument), enforces a minimum interval checked against the last attempt time (value for the owner to set), never retries after a failure, and the `IMP-053` read agent checks the attempt's status afterwards.
- **Irreversible effect:** runs missed while a job is paused are not replayed (unverified). The `IMP-053` read-only agent confirms the job state after every operation.
- **Scope of the grant:** Cloud Scheduler has no per-job IAM that works for this: the pre-gate (2026-12-20 and 2026-12-21) found that a condition on `resource.name` is accepted but not evaluated (an inference from two tries, by project ID and by project number, plus a control run that proved the harness; not confirmed from provider documentation). The grant is therefore project-wide (D21-5) and covers every job in the project, including the non-PF job of `gcp-scheduler-runner` (it could be paused or fired by a wrapper bypass); the per-job limit lives in the wrapper.
- **Still excluded for any class:** reading secret values, `actAs` on a service account not named in the allowlist, and Neon in slice 1.
- Slice 1 stays Level L: a new credentialed agent and hook is a security-control trigger and the change spans more than one repository.
- **What the 0% means for the first cut:** any class the agent can cover without owner approval of a deploy or a privilege change is a small share of the owner's real work. Adding the classes the owner actually uses (Cloud Run, API Gateway, IAM policy writes) moves the agent from "toggle jobs" to "change production and its permissions" with the owner's credential underneath. The intake must pick the classes, in order of exposure, and the owner accepts the residual risk per class in writing.

## Design decisions

- **Impersonation:** the wrapper passes the impersonation of the dedicated service account explicitly on every call (a flag overrides configuration properties) and checks the effective account before mutating. The owner holds the token-creator binding on it. The service account holds only the custom role of the allowlisted classes.
- **Credential source (ANSWERED D20-2: option b):** (a) a second `gcloud auth login` into a dedicated directory (a second copy of a broad refresh token), or (b) a named configuration in the default configuration directory selected by the wrapper with `CLOUDSDK_ACTIVE_CONFIG_NAME` (the wrapper sets it itself; there is no second directory, no copy, and `CLOUDSDK_CONFIG` is not used). A property allowlist applies to that configuration.
- **Wrapper:** an exact argument-shape allowlist (for example `scheduler jobs pause|resume <job> --location <loc>`), not a flag blocklist; it starts from an empty environment with a fixed PATH and interpreter, so no inherited `CLOUDSDK_*`, `PYTHONPATH`, proxy, or CA variable applies. It is a second entry point separate from the `IMP-053` wrapper, each with a hard-coded configuration and verb allowlist, each mapped to its own `agent_type`. It is never one wrapper with a runtime selector, and the `IMP-053` wrapper is not edited (that would reopen its criteria 3 and 6).
- **Hook:** scoped to this `agent_type` and fail-closed. It allows only an exact whole-line wrapper call and rejects every other `gcloud` form (direct, `GCLOUD`, absolute path, via `env`, `xargs`, or `bash -c`), any environment assignment prefix, and `auth` and `config` subcommands. `GUARD_FILES` is a regex over `.claude/hooks` and `.claude/agents`, so the hook, the adapter, the wrapper (which lives under `.claude/hooks`, next to the `IMP-053` one) and their tests are already covered; only the canonical `.agents/roles/<name>.md` is added by name, and the literal-name block in `coder_guard.py` is not needed because the wrapper path is covered by the regex (it is kept only if the wrapper is placed outside `.claude/hooks`). The adapter, the wrapper, the hook, `.claude/settings.json` and `scripts/sync-agents.py` are guard files: they are [OP] steps, not `pf-coder` work. A Read-deny rule covers the configuration and credential files used, and `gcloud` is added to `SECRET_DIRS` of the read-only hook (live probe). The wrapper uses a fixed absolute `gcloud` path and a fixed PATH (the read wrapper's lookup is not copied), pins the impersonated account (the wrapper reads the account email from its configuration at run time and compares the hash of that email with a hash constant in code, so no email is stored in the repository), builds argv with the impersonation flag on every call, checks its own integrity against a hash held outside the workspace, accepts only exact (alias to name and location) pairs (never a prefix; the non-PF runner job is excluded), and keeps an append-only local invocation log. The `RunJob` interval state is a 0600 file outside the workspace, under a lock, written before the call; a corrupt file means refuse; a timeout counts and reports "outcome unknown"; only the owner resets it.
- **API Gateway wrapper rules (DEFERRED out of 1a, 2026-12-21; kept for the future gateway slice):** the wrapper never takes a spec path from the agent. It reads the OpenAPI spec itself with `git show <owner-quoted SHA>:<fixed path>` from the `pf-svc-common` checkout, and that SHA also appears in the confirmation prompt (local refs can be forged). It writes the spec to a fresh 0700 temporary directory outside the workspace, passes it with the gcloud flag for the spec (the flag name is unverified), and deletes it afterwards. It generates the config ID itself, reads the backend account from the currently active config at run time (never from an argument or the repository), and runs the `IMP-043` drift check plus a content check before creating a config (every backend address equals the proxy, audiences match, security definitions and deadlines are present). Before every update it records the gateway's active config ID, and rollback is the same `gateways update` pointing back at it. Never allowed: `apis create|delete`, `api-configs delete`, `gateways create|delete`, gateway IAM bindings, `--flags-file`, `@file` values, `--grpc-files`, `--labels`, `--verbosity`, `--log-http`, and `--async`. It waits synchronously on gateway operations with a timeout, then stops and reports with no retry. The agent has Bash only, with no Edit or Write (as in `IMP-054`). Output has a format fixed by the wrapper, with redaction (no project IDs or service-account emails).
- **Per-command confirmation:** the prompt is a PreToolUse `ask` and is recorded as "not verified" in `docs/agents/hardening-status.md`, including whether it is honored in auto or bypass permission modes. Either an acceptance criterion probes it live (as `IMP-054` criterion 6 does), or the brief states that there is no per-command human check. Decided (D20-7, D21-1, D21-4): the agent works only in normal permission mode; the guard denies the wrapper unless `permission_mode` is the default mode (deny when missing). Consequence, accepted by the owner: the agent is unusable in the owner's usual auto sessions; the owner starts a normal-mode session for operations.
- **Kill switch:** removing the owner's token-creator binding on the dedicated service account, if pre-gate check 3 shows the owner's role does not already include `iam.serviceAccounts.getAccessToken`; otherwise disabling the dedicated service account. Criterion 4 tests whichever switch applies. Limits: it stops only the wrapper path; a misbehaving agent is stopped by removing the agent and its hook entry; IAM propagation has a delay; nothing auto-resumes a paused job.
- **No other caller:** the deny applies session-wide (in `.claude/settings.json`) to every agent type except this one, with unknown types failing closed (it depends on the `IMP-053` fix). `coder_guard` blocks `gcloud` only by command word, so `bash <wrapper>` or `python3 <wrapper>` would otherwise pass. A program that builds the call at run time stays a residual risk. The main session without hooks already holds the owner's credentials and gains nothing new.
- **Audit and rollback:** Admin Activity audit logs record the service account as the caller (the human who triggered it appears only if the Data Access logs on the IAM service (the whole service; capture of token generation not verified) show it; unverified). Pause and resume reverse each other, with the irreversible-effect note above; a gateway update reverses to the recorded previous config ID (the agent can never delete configs); the owner's own setup and teardown of the IAM objects keeps an etag-guarded policy snapshot.
- **Code Puppy:** the agent is not generated for Code Puppy until enforcement exists there (same rule as `IMP-053` and `IMP-054`); `scripts/sync-agents.py` needs the per-runtime exclusion.

## Constraints

- Never in parallel with `IMP-053` or `IMP-054`: they share `.claude/hooks/readonly_bash.py`, `.claude/settings.json`, `.agents/catalog.yaml`, the orchestrator roster, `runtime-boundaries.md`, and `scripts/sync-agents.py`.
- Hooks are best-effort. IAM on the service account bounds only the calls that go through the wrapper's allowlist; a bypass acts with the owner's permissions.
- The unknown-agent fail-closed fix (landed by `IMP-053`) must be present first.
- Public repository: no account ID, project ID, service-account email, token, or connection string in any artifact.
- Guard files cannot be written by `pf-coder`; those edits are [OP] (see `docs/agents/hardening-status.md`).

## Pre-gate verification checks [OP]

Before the decision gate, the owner runs one reviewed Cloud Shell script prepared by `pf-coder` under the `workflow.md` script flow (about 1 to 2 hours of owner time for Scheduler, plus about 1 to 2 hours for the gateway probes, about $0, sanitized results only, everything torn down):

1. Throwaway service account and custom role with pause, resume, and `RunJob` only (no `jobs.update`); `testIamPermissions`.
2. (Extended) Record a sanitized count of non-PF Scheduler jobs in the project, so D21-5 is made with the facts. A project-level binding with a condition on `resource.name`, two paused probe jobs with a harmless target, and a pause or resume probe on each: the allowed job succeeds, the other returns `PERMISSION_DENIED`. If conditions are unsupported, record that the grant is project-wide.
3. Repeat with the owner's token-creator binding removed, to check whether the owner's own role already includes `iam.serviceAccounts.getAccessToken` (if it does, criterion 4 cannot pass as written).
4. Gateway probes (DEFERRED out of 1a, 2026-12-21; own intake): `testIamPermissions` for the gateway permission set, a resource-level binding on a probe API and gateway with denial on a second API, whether `actAs` is required, and a config create plus rollback on the probe.
5. Whether the default ADC can be revoked or impersonated to narrow the bypass noted in the residual risk. ANSWERED 2026-12-21: a default ADC exists; decided 2026-12-21, not narrowed, residual accepted (D20-3 wording).

## Revisit and start conditions

1. `IMP-053` is accepted (it supplies the wrapper pattern and the post-state verification).
2. `IMP-054` is released (shared pf-base files; serialized).
3. `IMP-043` is released (API Gateway class only; not needed for 1a, 2026-12-21), and `IMP-029` is released.
4. The owner records D20-3 and D20-4 in writing (done 2026-12-20).
5. The owner approves the Queue rank and roadmap position proposed by intake round 4.

## Acceptance criteria (starting set)

1. A permitted mutation of each selected class (on a probe resource) is applied by the agent, and the `IMP-053` read-only agent confirms the resulting state after each operation (job state for Scheduler; the API Gateway part, a describe of the gateway plus the `IMP-043` drift check, is deferred out of 1a, 2026-12-21).
2. For Scheduler 1a, the evidence that no verb outside the slice is available is the sanitized role permission list plus `testIamPermissions` asking for `jobs.update`, `jobs.delete` and `setIamPolicy` and getting none (a live denial is not used: the role has no `jobs.get`). For other classes a provider `PERMISSION_DENIED` on a target that would otherwise succeed.
3. Every bypass is rejected by the hook, probed live with each agent type, including an unknown agent type and the main thread: a call of the wrapper by any other agent type, a direct or absolute-path `gcloud`, inline environment variables, inherited `CLOUDSDK_*`, proxy, and CA variables (ignored by the wrapper), a wrapper run whose effective account is not the dedicated service account (refused), `config set`, `--flags-file`, abbreviated flags, argument injection in the wrapper, and `python3 -c` for this agent.
4. When the kill switch (see Design decisions) is applied, the agent fails closed with no fallback to another credential.
5. Every executed operation is visible in a sanitized audit entry with the service account as the caller (the owner reads the Admin Activity entries; the agent does not), and in the append-only local invocation log. The owner is the caller of the impersonation, so these entries cannot separate a bypass from the owner acting.
6. The reverse operation of each allowed class was exercised once on a probe resource (for 1a, pause and resume on the throwaway probe job). The gateway rollback to the recorded previous config ID is deferred out of 1a with the API Gateway class (2026-12-21).
7. Invoke holders on every PF service show that the new identity is absent (never in `workload_policy`, no Cloud Run invoke).
8. A scan of the repositories, records, and probe transcripts finds no account ID, project ID, service-account email, token, or connection string.
9. `workflow.md` states when the agent is used and that Cloud Shell remains the fallback, and lists the operations that stay in Cloud Shell.
10. During a named 30-day acceptance period with at least N real operations per class (N set at the decision gate from the 90-day rate: about 51 a month for the gateway, deferred out of 1a, and about 22 a month for `RunJob`; pause and resume have no history, so a zero count proves nothing), the owner ran none of them by hand: attested by the owner and checked against the local invocation log (audit entries cannot separate the agent from the owner acting as caller). For Scheduler 1a, N is fixed on 2026-12-21 (D21-2): at least 10 `RunJob` over 30 days (real PF jobs) and at least 2 pause and 2 resume exercised on purpose (on the throwaway probe job, see the plan, step 5). If the owner still ran such operations by hand, the item is reviewed for closure, not extended.
11. A Read-deny probe on the configuration and credential files used by the wrapper; the custom role's permissions are listed in sanitized form with no `setIamPolicy` or `cloudscheduler.jobs.update`; a recorded acceptance that the grant is project-wide (D21-5, in place of the second-job probe). The gateway parts (no `apis.delete`, `apiconfigs.delete` or `gateways.delete`, `actAs` on the gateway's backend account only if required, a second-API probe) are deferred out of 1a (2026-12-21).
12. The per-command confirmation prompt is probed live in the permission mode the agent will actually use (normal mode, enforced: the guard denies unless the payload `permission_mode` is the default mode, and denies when the field is missing; the probe confirms the field inside a subagent). If it is not honored there, the brief states that there is no per-command human check and the owner re-accepts that under D20-3. The owner already accepted on 2026-12-21 (D21-4) that the agent works only in normal mode, not in auto sessions.
13. A stop rule: when the agent is blocked or the wrapper rejects a needed operation, it stops and reports; it never retries through another path.
14. (Deferred out of 1a, 2026-12-21, with the API Gateway class.) The `IMP-043` drift check passes before and after every gateway apply, and the content check rejects a spec whose backend address is not the proxy (probe).
15. The wrapper refuses a `RunJob` inside the minimum interval, a corrupt state file, a job name outside the hard-coded list, and the non-PF runner job (refusal probe).
16. The hook suite passes on the new tree and on the reverted tree; `scripts/sync-agents.py` produces no Code Puppy output for this agent.

## Rollout order and rollback

Rollout: (1) the pre-gate [OP] checks and the owner decisions; (2) the owner creates the dedicated service account, custom role, and bindings, with a policy snapshot; (3) the `pf-base` agent, wrapper, hook, and tests: `pf-coder` writes only the non-guard files; the adapter in `.claude/agents`, the wrapper and hook under `.claude/hooks`, `.claude/settings.json` and `scripts/sync-agents.py` are [OP] steps applied by the owner, or by the main session after the owner opens the guard for that step; (4) the live probes. Sessions restart to load the new definitions.

Rollback: revert the `pf-base` pull request (the hook suite must pass on the reverted tree); remove the owner's token-creator binding, then the role binding, then the custom role and the service account; restart sessions. No data changes.

## Rejected alternatives

- **Owner-minted per-session token:** the owner declined it; impersonation replaces it.
- **Reviewed scripts that the owner runs, with a paired rollback and a read-agent check** (the first reframing): the owner declined to run changes by hand. It stays the fallback while the agent does not exist.
- **GitHub Actions executes with a protected-environment approval and workload identity (agent prepares and dispatches):** the only option that binds approved to executed and keeps no credential on the machine; not chosen by the owner. It remains the safer alternative if the residual risk below becomes unacceptable.

## Cost

$0 recurring (a service account and a custom role). Superseded for slice 1a (2026-12-21): the cut 1a (Scheduler only) is about 1.5 to 3 days of engineering (D20-4), plus owner time for IAM setup and the Scheduler probes; the API Gateway part below is deferred. Earlier gateway-inclusive estimate (technical review, inferred, round 4): slice 1a about 4 to 5.5 days of engineering (fixed core 1.5 to 2 days, Scheduler 0.5 to 1 day, API Gateway 1.5 to 2.5 days), plus owner work of about 1 to 2 hours for the pre-gate extension, about 1 hour of IAM setup, and 2 to 3 hours of live probes. Slice 1b adds about 2 to 3 days. Product suggested a cap of about 3 days for 1a as an example; the estimate exceeds it, so D20-4 was about that gap (answered: cut to Scheduler only). Cheaper alternative: the manual Cloud Shell flow as it is.

## Residual risk

Impersonation is performed with the owner's own credential, so the service account's role bounds only the calls that go through the wrapper's allowlist. A bypass of the wrapper or the hook acts with the owner's permissions, which are broader. That is a higher risk class than the `IMP-053` token, which holds only a one-hour service-account credential. The hook can force this agent's own Bash through the wrapper; it cannot protect the machine as a whole: the default ADC read by Python or curl, an editable configuration directory (gcloud must write its cache there), a session started without hooks, and Code Puppy stay open. Only moving the credential off the machine closes them (the GitHub Actions alternative). The owner accepted impersonation in conversation on 2026-12-14; this wording was re-confirmed by the owner in writing on 2026-12-20 (D20-3) and the default-ADC residual was decided on 2026-12-21 (not narrowed, residual accepted). Hooks are best-effort. Deferred out of 1a (2026-12-21), for the future gateway slice: the API Gateway class makes the risk heavier: a gateway config can send backend-account tokens and users' JWTs to any URL, and only the wrapper's spec pinning and content check prevent that, not IAM.

## Open owner decisions

All ten items below are ANSWERED (ids in the list; the 2026-12-20 and 2026-12-21 answers are under "Owner decisions recorded"). The text is kept as history.

1. Rank (D15-1): ANSWERED 2026-12-15. Intake round 4 had proposed Queue rank 23 (after `IMP-050`); the owner decided the order `IMP-052`, `IMP-053`, `IMP-054`, `IMP-043`, `IMP-055`, `IMP-045`, so slice 1a is Queue rank 7 and `IMP-045` and the items between it and `IMP-036` move down by one. Product had asked that `IMP-045` not slip; the owner's decision overrides that. Compatibility: `IMP-043` (the gateway apply and rollback procedure and drift check) now precedes this item, so the gateway class can ship with it; `IMP-043` still needs its own recommendation. The condition on D20-3 and D20-4 was met on 2026-12-20; the gateway rollback requirement is deferred with the gateway class.
2. Credential source (D20-2): ANSWERED 2026-12-20, option (b).
3. Re-accept the residual risk with the wording above (D20-3): ANSWERED 2026-12-20.
4. Does 1a alone justify the cost (D20-4)? ANSWERED 2026-12-20: reduced to the Scheduler part. The technical estimate is about 4 to 5.5 days of engineering plus about 5 hours of owner work, against a suggested cap of about 3 days and an outcome of about 220 operations per 90 days. The owner either raises the cap or reduces 1a (for example the Scheduler part only, 1.5 to 3 days).
5. Whether a project-wide grant is acceptable if conditions are unsupported (D21-5): ANSWERED 2026-12-21, accepted.
6. (D15-6) ANSWERED 2026-12-15: the count is in History and is mostly manual `gcloud` use by the owner (not CI). Open: nothing further for the count.
7. The permission mode the agent runs in (D20-7): ANSWERED 2026-12-20, normal mode; reinforced 2026-12-21 (D21-1, D21-4).
8. Whether to enable Data Access logs (D20-8): ANSWERED 2026-12-20, enabled; later adjusted to the whole IAM service (see "Adjustment to D20-8").
9. The minimum interval for `RunJob` (D20-9): ANSWERED 2026-12-20, 5 minutes.
10. Whether 1b waits for `IMP-048` and `IMP-036` (D20-10): ANSWERED 2026-12-20, yes. (The question of splitting 1a if `IMP-043` slips is closed by the owner's order: `IMP-043` goes first.)

## Deferred and out of scope

- Neon mutation (slice 2), Cloud Run deploys and traffic changes (slice 1b needs its own intake), label changes, Scheduler `UpdateJob`, `CreateJob` and `DeleteJob`, Secret Manager writes, `setIamPolicy`, service accounts and keys, and any class the intake does not approve.

Discovered in: `IMP-053` intake review, 2026-12-14. Registered 2026-12-14 at the owner's request; reopened as an agent on 2026-12-14.

## Owner decisions recorded (2026-12-20)

Answered by the owner in conversation, accepting the proposals made to him:

- D20-2 Credential source: option (b), a named configuration in the default configuration directory, selected with `CLOUDSDK_ACTIVE_CONFIG_NAME`, no copy.
- D20-3 Residual risk: re-accepted in writing with the boundary wording of "Risks" above, unchanged (impersonation uses the owner's own credential; a bypass of the wrapper or hook acts with the owner's permissions; the machine as a whole is not protected).
- D20-4 Cost: slice 1a is cut to the Scheduler part only (about 1.5 to 3 days); the API Gateway class becomes a separate slice with its own intake, after `IMP-043` has a procedure.
- D21-5 Project-wide grant (listed here with the 2026-12-20 set because it was asked then; answered 2026-12-21): ACCEPTED (option A, 2026-12-21), after the pre-gate showed that Cloud Scheduler does not appear to evaluate `resource.name` conditions (see "Scheduler pre-gate results"). The per-job limit is set by the wrapper (hard-coded job names, exact argument allowlist, `RunJob` minimum interval 5 minutes), not by IAM. The project holds 3 Scheduler jobs, 1 of them not PF (the external `gcp-scheduler-runner` job); a wrapper bypass could pause or run that job, which the owner's own credential can already do (residual of D20-3).
- D20-7 Permission mode: normal mode with a per-command confirmation (not auto); acceptance criterion 12 is probed in that mode.
- D20-8 Data Access logs on the IAM service (the whole service; capture of token generation not verified): enabled (adjusted, see "Adjustment to D20-8"); the cost is measured in Billing after enabling (the pre-gate did not measure it) and the logs are turned off if it is not small.
- D20-9 `RunJob` minimum interval: 5 minutes.
- D20-10 Slice 1b waits for `IMP-048` and `IMP-036`.

## Owner decisions recorded (2026-12-21)

After the three gate reviews of the draft recommendation (reviewed; conditions applied in the record; owner approved 2026-12-21):

- D21-1 Enforce normal mode: the operator's guard denies the wrapper line unless the hook payload `permission_mode` is the default mode (deny when the field is missing) and returns `ask` showing verb, job alias and location; the step-4 probe confirms the payload carries `permission_mode` inside a subagent.
- D21-2 Criterion 10 N: at least 10 `RunJob` operations over 30 days, and at least 2 pause and 2 resume exercised on purpose.
- D21-3 Every operation requires an owner-quoted command naming job alias and verb (as `pf-git`), verified afterwards with `scheduler-jobs-describe` only (fixed fields), never with `logs-read`.
- D21-4 The owner ACCEPTS that the operator agent works only in normal permission mode, not in auto-mode sessions: the guard denies the wrapper unless `permission_mode` is the default mode (deny when missing), and the owner re-accepts that consequence. Consequence: the agent is unusable in the owner's usual auto sessions; the owner starts a normal-mode session for operations.
- D21-5 Project-wide grant accepted (see the 2026-12-20 list, where it was asked).

Also recorded: idempotency of each hard-coded `RunJob` target is checked, or the owner's acceptance recorded, before the first live `RunJob`. Default ADC: decided 2026-12-21, not narrowed, residual accepted (D20-3 wording); it is not an open follow-up.

## Step 2 applied (2026-12-21)

Step 2 (IAM identity) was applied by the owner with the owner-run script (local, gitignored, never committed) and verified by the script's own checks. Sanitized, no identifiers:

- One dedicated service account.
- One project custom role with exactly 3 permissions (Scheduler jobs pause, enable, run). The role was the script's own soft-deleted role, undeleted by an earlier rollback and apply cycle.
- A `testIamPermissions` probe as that account grants those 3 and does not grant update, delete, get or `setIamPolicy`.
- The account holds only that role at project level, with no condition (D21-5, project-wide).
- Token-creator on the account is held by 1 principal (the owner).
- Cloud Run invoke: the account holds service-level invoke on 0 of the 7 listed services. Service level only; inherited folder or organization bindings were not checked.
- IAM policy: 41 to 42 bindings, 74 to 75 members, audit configs 0 to 1.
- Kill switch: remove the owner's token-creator binding on the account, or run the script's rollback.

### Adjustment to D20-8 (owner decision A, 2026-12-21)

A service-level audit config for the IAM credentials service was rejected by Google (INVALID_ARGUMENT: the service does not exist or does not support service-level audit configuration). The script now enables Data Access logs (`DATA_READ`, `DATA_WRITE`) on the IAM service, that is the whole IAM service. Not verified: that this config captures service-account token generation (`GenerateAccessToken`) events; verify it in the step 5 live probes by looking for the owner's token call in the logs. Cost not measured: the owner reads Billing 3 to 7 days after (2026-12-24 to 2026-12-28) and applies D20-8 (turn it off if the cost is not small).

### Process notes

- The script took 8 revisions after its last security review; a third `pf-security-reviewer` pass is recommended by the assistant, not decided by the owner, before reuse.
- Real `gcloud` texts differed from assumptions (a missing service account returns "Unknown service account" or a permission-denied text containing "or it may not exist"; `gcloud projects get-iam-policy` has no `--policy-version` flag).
- No policy-version-3 request was verified. The script refuses a policy with a version below 3 and conditional bindings, but cannot see conditions hidden by a version 1 read (residual: the owner accepts it or closes it with a REST call).

## Scheduler pre-gate results (2026-12-20 and 2026-12-21)

Three runs of the owner-run script `scripts/imp-055-gcp-02.sh` (local, not in Git), sanitized, no identifiers; every run tore down with 0 leftovers and 0 unknown checks:

- Scheduler jobs in the project: 3 in total, 2 with the `pf-` prefix and 1 not PF (the external runner job).
- Token creation: the owner does not hold `getAccessToken` on a fresh service account without a binding (two consecutive explicit denials), so the token-creator binding is required and criterion 4 is reachable.
- Data Access logs for token creation: 0 audit entries configured; the owner can edit the project IAM policy, so enabling is feasible. The cost was not measured here; it is measured in Billing after enabling (decision 8).
- Condition on `resource.name`: IAM accepts it with the project ID and with the project number, but job A (the allowed one) is denied on resume, run and pause in both runs, so Cloud Scheduler does not appear to evaluate it for job isolation. This is an inference from two tries (project ID and project number) plus a control run that proved the harness, not a documented provider statement. Job B was denied too, so the isolation result is not valid.
- Control run (project-wide grant, no condition, typed confirmation): job A and job B both pass resume, run and pause, and `testIamPermissions` returns the three permissions. The probe harness works, so the failure was the condition. The `update` probe is denied in every run and is not evidence for criterion 2 (the role has no `jobs.get`); the role permission list and `testIamPermissions` are.
- Consequence: IAM cannot isolate one Scheduler job; the limit lives in the wrapper (D21-5, option A).

## Amendment (2026-12-28, execute parked)

Scope decided by the owner after the agent-tooling reviews. The owner approved this amendment on 2026-12-28 in conversation (the `Approved:` line at the end of this amendment); the approval covers only the parking of `execute`, no Product-review or Tech-review line is recorded for it, and the top-of-file `Approved:` is unchanged.

- `execute` of Cloud Run Jobs (the `pf-db-migrate` migration job) stays out of scope for this item. Parked, not rejected. The operator stays Scheduler-only (`pause`, `resume`, `run`).
- Re-entry trigger: a concrete migration case that re-running the failed migrate job in GitHub Actions (or a `workflow_dispatch`) cannot serve.
- Conditions before it re-enters: one authoritative production migration path or a shared concurrency lock; the Job image checked against `main`; the seed flag readable for Jobs, with a Job-shaped test; a named rollback; `modules/pf-db/AGENTS.md` corrected.

Approved: 2026-12-28 by the owner (conversation)
