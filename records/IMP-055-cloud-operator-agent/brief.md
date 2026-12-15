# Brief: cloud operator agent

Date: 2026-12-14

Status: proposed; intake round 3 (2026-12-14): product and technical DEFER of the Queue rank (not of the item) pending owner decisions 3, 4, 6 and the pre-gate [OP] checks; not ranked

Level: L

Scope: A dedicated agent performs mutating GCP operations with `gcloud` through a pinned configuration that impersonates a dedicated, narrowly scoped service account, so the owner no longer runs each cloud change by hand. Neon is a later slice.

Related artifacts: `records/IMP-053-cloud-read-agent/brief.md` (the read-only agent; its wrapper pattern and post-state verification are reused, not its wrapper); `records/IMP-054-git-operations-agent/brief.md` (same pf-base files, serialized); `workflow.md` (Cloud Shell scripts section, the current manual flow and fallback)

Approved: pending

Superseded-by: none

Type: security

## History

- 2026-12-14: registered as a mutating `cloud-operator-agent`; the first intake review (product DEFER, technical DEFER and REFRAME) recommended reframing it as reviewed scripts that the owner runs.
- 2026-12-14: the owner declined that reframing ("I do not want to run them by hand; an agent must do it") and chose a direct agent that uses the `gcloud` and `neonctl` CLIs, without a per-session token, accepting impersonation of a dedicated service account for GCP and Neon as a later slice. This brief restores the agent objective with those decisions.

## Objective

A dedicated agent runs mutating `gcloud` commands from an exact allowlist, through a wrapper that makes `gcloud` impersonate a dedicated service account (no per-session token to mint). The service account's custom role bounds only the calls that go through the wrapper's allowlist. Because impersonation is performed with the owner's own credential, the boundary is only as strong as the wrapper and the hook: a bypass acts with the owner's permissions, not the service account's (see Residual risk).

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

1. Slice 1, GCP only: `pf-base` and IAM, after `IMP-053` is accepted and `IMP-054` is released.
2. Slice 2, Neon: `neonctl` for control-plane operations (projects and branches), decided separately. Grants, roles, and migrations stay with `pf-db`. The agent's Neon API key cannot be narrowed as far as known (not verified for the owner's plan), so the boundary there is the hook and the wrapper only; slice 2 needs its own risk acceptance.

## Operation classes (decided at the intake restart)

From the technical review of 2026-12-14 (GCP permission semantics, not verified live):

- **Plausibly bounded by a custom role (all unverified live):** Cloud Scheduler job `pause` and `resume` (separate permissions; check whether `jobs.get` is also needed). Candidates the intake may add, each with its own owner risk acceptance: `run.jobs.run` without overrides (only if PF has Cloud Run jobs), and Monitoring alert-policy enable and disable.
- **Not boundable by IAM, excluded:** label changes (a label change needs the same permission as a full update: `run.services.update`, `cloudscheduler.jobs.update`, `secrets.update`), `setIamPolicy` on any resource, Cloud Run service updates, Scheduler target or OIDC changes, Scheduler force-run (`cloudscheduler.jobs.run`, which makes a workload call through the gateway), service accounts, keys and token-creator grants, and Secret Manager writes.
- **Scope of the grant:** Cloud Scheduler may have no per-job IAM; whether IAM Conditions on `resource.name` work for it is unverified. If they do not, a pause grant covers every job in the project, possibly including non-PF jobs of `gcp-scheduler-runner` (shared outside PF; whether it shares the project is unverified).
- **Irreversible effect:** runs missed while a job is paused are not replayed (unverified). The `IMP-053` read-only agent confirms the job state after every operation.
- Slice 1 stays Level L: a new credentialed agent and hook is a security-control trigger and the change spans more than one repository. A Level M cut is not available.

## Design decisions

- **Impersonation:** the wrapper passes the impersonation of the dedicated service account explicitly on every call (a flag overrides configuration properties) and checks the effective account before mutating. The owner holds the token-creator binding on it. The service account holds only the custom role of the allowlisted classes.
- **Credential source (owner decision, open):** (a) a second `gcloud auth login` into a dedicated directory (a second copy of a broad refresh token), or (b) a named configuration in the default directory selected by the wrapper, with no copy. The technical review recommends (b).
- **Wrapper:** an exact argument-shape allowlist (for example `scheduler jobs pause|resume <job> --location <loc>`), not a flag blocklist; it starts from an empty environment with a fixed PATH and interpreter, so no inherited `CLOUDSDK_*`, `PYTHONPATH`, proxy, or CA variable applies. It is a second entry point separate from the `IMP-053` wrapper, each with a hard-coded configuration and verb allowlist, each mapped to its own `agent_type`. It is never one wrapper with a runtime selector, and the `IMP-053` wrapper is not edited (that would reopen its criteria 3 and 6).
- **Hook:** scoped to this `agent_type` and fail-closed. It allows only an exact whole-line wrapper call and rejects every other `gcloud` form (direct, `GCLOUD`, absolute path, via `env`, `xargs`, or `bash -c`), any environment assignment prefix, and `auth` and `config` subcommands. The wrapper, the hook, their directories (`GUARD_DIRS`), and their tests go into the `coder_guard` guard set; a Read-deny rule covers the configuration and credential files used.
- **Per-command confirmation:** the prompt is a PreToolUse `ask` and is recorded as "not verified" in `docs/agents/hardening-status.md`, including whether it is honored in auto or bypass permission modes. Either an acceptance criterion probes it live (as `IMP-054` criterion 6 does), or the brief states that there is no per-command human check.
- **Kill switch:** removing the owner's token-creator binding on the dedicated service account, if pre-gate check 3 shows the owner's role does not already include `iam.serviceAccounts.getAccessToken`; otherwise disabling the dedicated service account. Criterion 4 tests whichever switch applies.
- **No other caller:** the hook rejects any call of the wrapper by every agent type other than this one, including unknown types (`coder_guard` blocks `gcloud` by command word, but the wrapper has another name). The main session without hooks already holds the owner's credentials and gains nothing new.
- **Audit and rollback:** Admin Activity audit logs record the service account as the caller (the human who triggered it appears only if token-creator Data Access logs are enabled; unverified). Pause and resume reverse each other, with the irreversible-effect note above; the owner's own setup and teardown of the IAM objects keeps an etag-guarded policy snapshot.
- **Code Puppy:** the agent is not generated for Code Puppy until enforcement exists there (same rule as `IMP-053` and `IMP-054`); `scripts/sync-agents.py` needs the per-runtime exclusion.

## Constraints

- Never in parallel with `IMP-053` or `IMP-054`: they share `.claude/hooks/readonly_bash.py`, `.claude/settings.json`, `.agents/catalog.yaml`, the orchestrator roster, `runtime-boundaries.md`, and `scripts/sync-agents.py`.
- Hooks are best-effort. IAM on the service account bounds only the calls that go through the wrapper's allowlist; a bypass acts with the owner's permissions.
- The unknown-agent fail-closed fix (landed by `IMP-053`) must be present first.
- Public repository: no account ID, project ID, service-account email, token, or connection string in any artifact.
- Guard files cannot be written by `pf-coder`; those edits are [OP] (see `docs/agents/hardening-status.md`).

## Pre-gate verification checks [OP]

Before the decision gate, the owner runs one reviewed Cloud Shell script prepared by `pf-coder` under the `workflow.md` script flow (about 1 to 2 hours of owner time, about $0, sanitized results only, everything torn down):

1. Throwaway service account and custom role with pause and resume only; `testIamPermissions`.
2. (Extended) Record a sanitized count of non-PF Scheduler jobs in the project, so decision 5 is made with the facts. A project-level binding with a condition on `resource.name`, two paused probe jobs with a harmless target, and a pause or resume probe on each: the allowed job succeeds, the other returns `PERMISSION_DENIED`. If conditions are unsupported, record that the grant is project-wide.
3. Repeat with the owner's token-creator binding removed, to check whether the owner's own role already includes `iam.serviceAccounts.getAccessToken` (if it does, criterion 4 cannot pass as written).
4. Whether the default ADC can be revoked or impersonated to narrow the bypass noted in the residual risk.

## Revisit and start conditions

1. `IMP-053` is accepted (it supplies the wrapper pattern and the post-state verification).
2. `IMP-054` is released (shared pf-base files; serialized).
3. The intake is restarted with the product and technical roles and the owner approves its Queue rank and roadmap position.

## Acceptance criteria (starting set)

1. A permitted mutation (pausing a probe Scheduler job) is applied by the agent, and the `IMP-053` read-only agent confirms the job state after each operation.
2. A mutation outside the allowed classes (for example a Cloud Run update, an IAM policy write, a Secret Manager write) returns `PERMISSION_DENIED` from the provider, on a target that would otherwise succeed.
3. Every bypass is rejected by the hook, probed live with each agent type, including an unknown agent type: a call of the wrapper by any other agent type, a direct or absolute-path `gcloud`, inline environment variables, inherited `CLOUDSDK_*`, proxy, and CA variables (ignored by the wrapper), a wrapper run whose effective account is not the dedicated service account (refused), `config set`, `--flags-file`, abbreviated flags, argument injection in the wrapper, and `python3 -c` for this agent.
4. When the kill switch (see Design decisions) is applied, the agent fails closed with no fallback to another credential.
5. Every executed operation is visible in a sanitized audit entry with the service account as the caller.
6. The reverse operation of each allowed class was exercised once on a probe resource.
7. Invoke holders on every PF service show that the new identity is absent (never in `workload_policy`, no Cloud Run invoke).
8. A scan of the repositories, records, and probe transcripts finds no account ID, project ID, service-account email, token, or connection string.
9. `workflow.md` states when the agent is used and that Cloud Shell remains the fallback, and lists the operations that stay in Cloud Shell.
10. During a named 30-day acceptance period with a minimum count of real operations (to be set at the decision gate), the owner ran no pause or resume by hand: attested by the owner and checked by the `IMP-053` read agent, which finds zero Admin Activity audit entries for Scheduler pause and resume with the owner as caller.
11. A Read-deny probe on the configuration and credential files used by the wrapper; the custom role's permissions are listed in sanitized form with no `actAs`, `setIamPolicy`, `cloudscheduler.jobs.run`, or `cloudscheduler.jobs.update`; a probe on a second job outside the allowed scope, or a recorded acceptance that the grant is project-wide.
12. The per-command confirmation prompt is probed live in the permission mode the agent will actually use. If it is not honored there, the brief states that there is no per-command human check and the owner re-accepts that under decision 3.
13. A stop rule: when the agent is blocked or the wrapper rejects a needed operation, it stops and reports; it never retries through another path.
14. The hook suite passes on the new tree and on the reverted tree; `scripts/sync-agents.py` produces no Code Puppy output for this agent.

## Rollout order and rollback

Rollout: (1) the pre-gate [OP] checks and the owner decisions; (2) the owner creates the dedicated service account, custom role, and bindings, with a policy snapshot; (3) the `pf-base` agent, wrapper, hook, and tests, with guard-file edits applied under [OP]; (4) the live probes. Sessions restart to load the new definitions.

Rollback: revert the `pf-base` pull request (the hook suite must pass on the reverted tree); remove the owner's token-creator binding, then the role binding, then the custom role and the service account; restart sessions. No data changes.

## Rejected alternatives

- **Owner-minted per-session token:** the owner declined it; impersonation replaces it.
- **Reviewed scripts that the owner runs, with a paired rollback and a read-agent check** (the first reframing): the owner declined to run changes by hand. It stays the fallback while the agent does not exist.
- **GitHub Actions executes with a protected-environment approval and workload identity (agent prepares and dispatches):** the only option that binds approved to executed and keeps no credential on the machine; not chosen by the owner. It remains the safer alternative if the residual risk below becomes unacceptable.

## Cost

$0 recurring (a service account and a custom role). Effort is not sized; the technical review inferred about 2 to 3 days (almost all fixed) plus owner IAM work per class. Cheaper alternative: the manual Cloud Shell flow as it is.

## Residual risk

Impersonation is performed with the owner's own credential, so the service account's role bounds only the calls that go through the wrapper's allowlist. A bypass of the wrapper or the hook acts with the owner's permissions, which are broader. That is a higher risk class than the `IMP-053` token, which holds only a one-hour service-account credential. The hook can force this agent's own Bash through the wrapper; it cannot protect the machine as a whole: the default ADC read by Python or curl, an editable configuration directory (gcloud must write its cache there), a session started without hooks, and Code Puppy stay open. Only moving the credential off the machine closes them (the GitHub Actions alternative). The owner accepted impersonation in conversation on 2026-12-14; this wording is new and must be re-confirmed by the owner in writing before the decision gate. Hooks are best-effort.

## Open owner decisions

1. Rank: deferred until decisions 3, 4, and 6 are answered and the pre-gate [OP] results are recorded. Proposed then: immediately after `IMP-050` in the roadmap order (Project rank 23, the number after `IMP-050`=22; the deferred items shift down by one); the alternative, rank 7, displaces orders 7 to 14 and is not recommended. The Project wins on a difference with the roadmap.
2. Credential source: option (a) or (b) above.
3. Re-accept the residual risk with the wording above.
4. Whether pause and resume alone justify the fixed cost (technical estimate 2 to 3 days, almost all fixed).
5. Whether a project-wide pause grant is acceptable if conditions are unsupported.
6. The count of mutating operations run by hand in the last 90 days, by class, and the share the slice 1 classes cover (product condition; under about half means the item should not proceed as Level L).
7. The permission mode the agent runs in (it decides how the confirmation prompt can be probed).
8. Whether to enable token-creator Data Access logs so the human who triggered an operation is attributed (volume small; cost not verified).

## Deferred and out of scope

- Neon mutation (slice 2), Cloud Run deploys and traffic changes, label changes, Scheduler force-run, Secret Manager writes, `setIamPolicy`, service accounts and keys, and any class the intake does not approve.

Discovered in: `IMP-053` intake review, 2026-12-14. Registered 2026-12-14 at the owner's request; reopened as an agent on 2026-12-14.
