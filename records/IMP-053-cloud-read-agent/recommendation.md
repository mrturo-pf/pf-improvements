# Recommendation: cloud read-only agent

Date: 2026-12-18

Status: both decision gates returned APPROVED WITH CONDITIONS on 2026-12-18 (see Gate results); the owner accepted the scope decisions below; approved by the owner on 2026-12-18 (conversation) with the gate conditions below

Level: L

Brief: [`brief.md`](brief.md) (frozen 2026-12-18). Evidence: [`investigation.md`](investigation.md).

Labels: **[V]** verified in a file or live; **[I]** inferred; **[U]** unknown or not checkable offline. Drafted by `pf-thinker` from the brief, the investigation and the `pf-base` agent files; nothing on the GCP or Neon side was re-checked for this draft beyond the live facts of the investigation.

## 1. Options

### GCP identity

| Option | Verdict |
| --- | --- |
| **G-A (recommended)** A dedicated service account with no keys. The owner mints a token of at most 1 hour per session by impersonating it, into a dedicated `gcloud` configuration directory outside the workspace; only the wrapper uses it. Cost $0 [I]. | The brief's design. A leak or bypass exposes read metadata for under an hour. No standing credential, which matches `IMP-057`. |
| G-B The same account, but the wrapper impersonates it on every call with the owner's broad credential (the `IMP-055` pattern). | Loses: a wrapper or hook bypass acts with the owner's credential; the brief forbids it. `IMP-055` records this as its higher risk class [V]. |
| G-C Status quo: Cloud Shell with the owner as courier. | Fallback only; it does not meet the objective. |

A service-account key is not an option (brief non-objective; and no organization policy blocks keys or sets an expiry [V live]).

### Neon read path

| Option | Verdict |
| --- | --- |
| **N-A (recommended)** A dedicated login role created by a `pf-db` script (precedent: the `pf_svc_user_runtime` role script [V]); its password in a 0600 pgpass file in the dedicated directory; the wrapper runs only pre-approved query files. $0 recurring. | Grants are the boundary. `PUBLIC` has no table grants, no `pf_*` default privileges exist and `PUBLIC` cannot create in `public` [V live], so the role starts from nothing. |
| N-B The Neon MCP connector narrowed to read-only. | Loses: it connects as `neondb_owner` (create-role, bypass-RLS) [V live]; "read-only" there is client-side tool filtering, not grants. The owner chose deny. |
| N-C A `neonctl` API key. | Loses: brief non-objective; it reaches the control plane. |

## 2. GCP permissions

Recommended: one project-level **custom role** (working name `pfAgentCloudRead`) plus one conditioned predefined binding for logs. Predefined viewer roles grow silently when Google adds permissions, and `roles/iam.securityReviewer` is very broad [I]; a fixed list is easier to review and to drift-check.

| Allowed verb (through the wrapper) | Permissions |
| --- | --- |
| `run services`/`revisions` `list`, `describe` | `run.services.{get,list}`, `run.revisions.{get,list}`, `run.configurations.{get,list}`, `run.routes.{get,list}`, `run.locations.list` |
| `run jobs` and `executions` `list`, `describe` | `run.jobs.{get,list}`, `run.executions.{get,list}` |
| `run services` and `jobs` `get-iam-policy` | `run.services.getIamPolicy`, `run.jobs.getIamPolicy` |
| `scheduler jobs list`, `describe` | `cloudscheduler.jobs.{get,list}`, `cloudscheduler.locations.{list,get}` |
| `projects get-iam-policy` | `resourcemanager.projects.{get,getIamPolicy}` |
| `iam service-accounts list`, `get-iam-policy`, `keys list` | `iam.serviceAccounts.{get,list,getIamPolicy}`, `iam.serviceAccountKeys.list`, `iam.roles.{get,list}` |

**Logs:** `roles/logging.viewAccessor` with an IAM condition on one log view of `_Default`, whose filter keeps only Cloud Run revision, Cloud Run job and Scheduler job entries of the named PF services and jobs [I; condition support for views is U]. Never `roles/logging.viewer` (reads all of `_Default`).

**Tier 2, only if the owner asks (metadata only):** API Gateway `apis`/`apiconfigs`/`gateways` get and list (the wrapper never passes `--view`, since `FULL` returns the spec with direct service addresses); Artifact Registry repository and image lists; Secret Manager secret and version metadata; Parameter Manager parameter names only.

**Explicitly absent (must hold after creation):** basic Viewer; `secretmanager.versions.access`; `parametermanager.parameterVersions.{get,render}`; `iam.serviceAccounts.{actAs,getAccessToken,getOpenIdToken,signBlob,signJwt,implicitDelegation}` and `iam.serviceAccountKeys.create`; `run.routes.invoke`, `run.jobs.{run,runWithOverrides}`, `cloudscheduler.jobs.run`; `storage.objects.{get,list}`; `logging.privateLogEntries.list`; `bigquery.tables.getData` and `bigquery.jobs.create`; every `*.setIamPolicy`.

**Not verifiable offline [U]:** the current contents of the predefined viewer roles; whether every listed permission is allowed in a custom role; whether `gcloud` needs `serviceusage.services.use` with a service-account token. **Live verification (owner):** `testIamPermissions` as the new account, on the project and on one service, with the whole excluded list; the answer must be empty.

**Describe output is sensitive [I]:** `run services describe` returns plain environment values; `scheduler jobs describe` returns the target, headers, body and the OIDC account. Redaction in the wrapper is required.

## 3. Read contract (draft)

- **Allowed:** only the wrapper verbs above, each with an exact argument shape: group and subcommand; a resource name matching `^[a-z][a-z0-9-]{0,62}$`; `--region` or `--location` from a fixed list; `--limit` at most 200; for logs `--freshness` at most 7 days. The wrapper sets `--project` (read from a 0600 file in the dedicated directory, never from the repository) and a fixed `--format` per verb. An allowlist, not a flag blocklist.
- **Blocked:** everything else, including any direct `gcloud` call; the `auth` and `config` groups and `print-access-token`; the flags `--impersonate-service-account`, `--account`, `--configuration`, `--access-token-file`, `--flags-file`, `--format`, `--project`, `--billing-project`, `--log-http`, `--verbosity` and `--view`; `@file` values; every mutating verb; `logging read` with an agent-written filter. The brief's flag list becomes wrapper test cases.
- **Redaction (on the JSON before printing):** project ID and number; service-account addresses (aliases or a short hash); user emails (hash); `*.run.app` hosts; environment variables as names only; Scheduler jobs reduced to name, schedule, state, `lastAttemptTime` and `status.code`; IAM policies as role to redacted members plus a flag for `allUsers`/`allAuthenticatedUsers`; logs reduced to fixed fields (time, severity, service, revision, method, path without query, status, latency, and `event`, `request_id`, `outcome`, `reason`), never `textPayload`, headers, remote address, user agent or referer; a hard output cap.
- **Neon (slice 2):** only through the dedicated role and the pre-approved query files (catalog and privilege checks, approximate counts from `pg_stat_user_tables`, `alembic_version`, reference-domain counts), each inside a read-only transaction. Grants, not the queries, are the boundary.
- **When to use it:** any read covered by the verb table while a valid token exists. **Cloud Shell or the script flow stays the fallback** when the token is expired or the owner cannot mint one, when the read is outside the allowlist (Admin Activity audit logs, BigQuery, tier 2 if not adopted), for any mutation, and for any evidence the agent returned as denied. The agent never retries through another path.

## 4. Wrapper and hook design

- **Unknown-agent fix (lands first, its own pull request, [OP]):** `.claude/hooks/readonly_bash.py` returns success for any non-empty agent type outside `READ_ONLY_AGENTS` [V]. Pass only for an explicit set of agents that carry their own hook; every other type, built-in subagents included, gets the full check; plus a drift test that every Bash-capable agent declares its own guard. [I] Built-in subagents under an orchestrator session become read-only (gate question).
- **Hook:** the draft recommends adding the cloud agent's rule inside `readonly_bash.py` (already a guard file) instead of a new hook file: the normal read-only set plus exactly one extra form, the whole line `python3 <absolute wrapper path> <args>`, with no pipe or separator. The brief's separate hook is equally valid (gate question).
- **Wrapper:** a Python script in `pf-base` plus a data file with the allowlist, both listed in `GUARD_FILES` explicitly (the edit check covers files, not directories [V]). It starts from a clean environment with a fixed `PATH` and only the config directory, the token file and the no-prompt variables; it fails closed when the token file is missing, not mode 0600, not owned by the user or older than 55 minutes, or when the dedicated directory holds any stored credential (so an accidental login there cannot become a fallback); on a 401 or 403 it prints "token expired or denied; owner must mint" and exits, with no retry and no other credential. [I] `gcloud` does not refresh a raw access token; [U] the exact error on expiry (live probe).
- **Token minting (owner, per session):** one impersonated `print-access-token` with `umask 077` into the token file, lifetime at most 1 hour. Only the owner holds token-creator on the account. [U] Whether the owner's role already includes `getAccessToken` (`IMP-055` pre-gate check 3); the inventory must list every project-level `serviceAccountTokenCreator` and `serviceAccountUser` holder.
- **Read-deny:** a `Read` deny rule for the dedicated directory next to the existing `gcloud` rule in `.claude/settings.json`; the directory name added to the secret directories of `readonly_bash.py`; `coder_guard` refuses any command that names the wrapper path. Residual: `python3 -c` by `pf-coder` could read the token (the accepted class in `docs/agents/hardening-status.md`).
- **Code Puppy:** `scripts/sync-agents.py` writes an adapter for every role [V]; add a Claude-only set so no Code Puppy output is generated for this agent, and fail if a stale file exists.
- **Neon MCP connector denial (owner decision 2026-12-18):** PF agents with explicit tool lists already lack MCP tools [V]; the exposure is the main session and built-in subagents [I]. Enforcement is either a provider-side disconnect or a deny rule in project settings; it lands with the first `pf-base` pull request because it is a guard-file edit [OP] (gate question).

## 5. Rollout and rollback

Preconditions: `IMP-029` released (true) and `IMP-054` not in flight. For slice 2: after `IMP-052` and never in parallel with `IMP-044`.

Slice 1 (GCP):

1. `pf-base` pull request A [OP]: the unknown-agent fix, the drift test, the Neon connector denial; probe with an unknown and a built-in agent type. Rollback: revert; the hook suite must pass on the reverted tree.
2. IAM [OP]: sanitized policy snapshot with its etag; create the account with no keys, the custom role, the project binding, the log view and its conditioned binding, and token-creator for the owner on the account; then `testIamPermissions` on the excluded list (empty) and a sanitized policy listing. Rollback: remove the bindings, then the view, then the custom role, then the account; check against the snapshot.
3. `pf-base` pull request B: the role file, catalog, roster, `runtime-boundaries.md`, the sync exclusion (`pf-coder`); the wrapper, allowlist, hook rule, `GUARD_FILES`, settings deny, secret directories and tests [OP]. Rollback: revert.
4. Probes [OP]: acceptance criteria 1, 2, 5, 7 and 9; criterion 3 as a provider denial; an expiry probe with a stale token; bypass probes per agent type.
5. Documentation: `workflow.md` (when to use the agent; Cloud Shell as fallback), the orchestrator "Evidence and access" bullet, and one line in the `IMP-029` contract (control plane only, never in `workload_policy`, no invoke, no `X-PF-*`).

Criterion 3 caution [I]: the brief's probe (updating a Cloud Run service's labels) would create a revision if the denial unexpectedly fails; prefer `testIamPermissions` plus a harmless real write that the owner's account would succeed at. The criterion wording would change (gate question).

Slice 2 (Neon):

6. `pf-db` pull request: the role script (no superuser, create-db, create-role, bypass-RLS or replication; connection limit 1; statement, idle-in-transaction and lock timeouts; `default_transaction_read_only` as a hint only), `CONNECT`, `USAGE` on `public`, `SELECT` on reference tables and `alembic_version`; the grant matrix; a drift check that no income or user table is granted. A limit of 1 fits the operator connection reservation [V]. The owner runs it and lists effective privileges. Rollback: revoke, drop owned, drop the role, delete the password file, revert.
7. `pf-base` pull request C: the Neon verbs and query files; probes: an insert into a reference table denied, a select on a payroll table denied, a privilege sweep across all tables.

## 6. Risks and residual risk

- **Same operating-system user [V]:** the owner's broad credentials sit on the machine; hooks are best-effort and a session without `--agent` has no hooks. Only IAM and grants bound the agent's own credential.
- **Token leak:** read metadata for under an hour; redaction lives in the wrapper, so a bypass of the wrapper with the token returns unredacted metadata (environment values, Scheduler bodies, emails) [I].
- **`IMP-057`:** aligned (no key on the new account; fail closed). Tension: the Neon password is a long-lived secret (rotate on a cadence, or `VALID UNTIL` if Neon honors it [U]); it protects reference data only.
- **Log retention [V live]:** `_Default` keeps 30 days; logs from 2026-12-05 expire about 2027-01-04, likely before slice 1 lands [I]. Capture any `IMP-029` log evidence still needed by Cloud Shell, or raise the retention (a cost decision). The log view covers `_Default` only, so Admin Activity audit logs (`_Required`, 400 days) are out of reach, which `IMP-055` criterion 10 needs.
- **Neon [I]:** `PUBLIC` keeps `TEMPORARY` on the database (temp tables, no persistent effect); approximate payroll row counts are visible through `pg_stat_user_tables` (accepted by the brief); every query wakes the compute.
- **Maintenance debt:** the grant matrix for each new reference table, the verb allowlist, and custom-role drift.

## 7. Questions for the gates

Product: (1) core read set only (Run, Scheduler, IAM policies, PF logs) or also tier 2? (2) accept about one mint command per hour of agent use? (3) capture `IMP-029` log evidence by Cloud Shell before about 2027-01-04, or pay for longer retention? (4) Neon password: long-lived with rotation, or per-session `VALID UNTIL` if supported? (5) Neon connector: account-level disconnect (also removes it from the owner's own sessions) or a project-settings deny? (6) Admin Activity audit reads: in this item or deferred? (7) is slice 2 still worth doing once `pg_stat_user_tables` and catalog checks are available?

Technical: (1) custom role or verified predefined roles, and who runs the role description and `testIamPermissions` before binding? (2) fold the rule into `readonly_bash.py` or keep a separate hook? (3) accept that the unknown-agent fix makes built-in subagents read-only under orchestrator sessions? (4) change criterion 3's probe as above? (5) the clean environment drops proxy and certificate variables: fail closed on proxied networks, or allowlist named variables? (6) does the owner's role include `getAccessToken`; who else can mint for or attach the account? (7) does `gcloud` with a token file fall back to anything once expired (live probe)? (8) accept the `pf-coder` residual with only the `coder_guard` path check? (9) does Neon honor `VALID UNTIL`; accept temp tables through `PUBLIC`?

## Gate results and owner decisions (2026-12-18)

Product gate (APPROVED WITH CONDITIONS): slice 1 (GCP, core read set) approved; tier 2 reads cut; Admin Activity audit reads deferred to `IMP-055` with Cloud Shell as the fallback; Neon slice 2 is a separate decision after slice 1 is accepted; no paid log retention; one documented mint command and fail-closed on expiry; the first `pf-base` pull request ships alone.

Technical gate (APPROVED WITH CONDITIONS), answers to section 7: custom role, checked live before any binding (permissions testable in a custom role, log-view filter support, and the filter must exclude `cloudaudit.googleapis.com/*`); the rule goes inside `readonly_bash.py`, for the exact agent type and the exact line `python3 -I <absolute wrapper path> <args>`; the unknown-agent fix uses an explicit pass set (`pf-coder`, `pf-tester`) and built-in subagents get the full check; criterion 3 changes by amendment (see the brief); a clean environment that fails closed on proxy variables unless a live probe shows they are needed; token-creator only on the account itself, with a live inventory of every holder of token-creator, `serviceAccountUser` and `workloadIdentityUser` including folder and organization levels; expiry, missing-token and empty-token probes; the `pf-coder` residual accepted with `SECRET_DIRS`, the `Read` deny, the `coder_guard` path refusal and `GUARD_FILES` covering the wrapper, its data file and the adapter. The Neon connector denial ships in the first pull request, with the test update for `Read`-only deny rules in the settings guard tests, and a fallback defined in advance.

Owner decisions: scope (tier 2 cut, Neon slice 2 deferred), the connector denial mechanism with the account-level disconnect as the fallback, and proxy variables only if a live probe shows they are needed: accepted as recommended. No capture of the `IMP-029` logs before about 2027-01-02 is needed.

Approved: 2026-12-18 by the owner (conversation), with the conditions of both gates.

Open: the checks before IAM changes (live, owner).

Moved out of this item (2026-12-18, owner): the technical gate found that the per-machine `.claude/settings.local.json` allows `gh run *` and `gh pr *` without a prompt. It concerns git and `gh` operations, so it belongs to `IMP-054` (its plan, slice 1, already lists that check) and is recorded in its change log.
