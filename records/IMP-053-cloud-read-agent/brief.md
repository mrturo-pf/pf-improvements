# Brief: cloud read-only agent

Date: 2026-12-14

Status: planned

Level: L

Scope: A dedicated read-only agent answers GCP and Neon evidence questions with sanitized output, so the owner is no longer the courier of Cloud Shell script results.

Related artifacts: `records/IMP-029-scheduler-workload-authentication/plan.md` (discovered there); `records/IMP-052-contribution-cap-seed-correction/plan.md` (slice 2 follows it); `records/IMP-054-git-operations-agent/brief.md` (serialized in pf-base); `records/IMP-044-migration-downgrade-safety/plan.md` (pf-db lane); `workflow.md` (Cloud Shell scripts section)

Approved: 2026-12-18 by the owner (conversation); the brief is frozen from this date: corrections are dated amendments or a superseding brief, not rewrites. The live investigation checks (blocking condition 6) stay open blockers for the recommendation gate.

Superseded-by: none

Type: security

## Objective

A dedicated read-only agent answers GCP and Neon evidence questions with sanitized output (metadata, counts, and hashes only), through provider-side read-only permissions, so the owner no longer runs a Cloud Shell script and pastes its result for every evidence question.

## Non-objectives

- No mutation of any kind, on GCP or on Neon.
- No raw business rows, payslip, salary, or secret values: metadata, counts, and hashes only.
- No reuse of the runtime, deployer, owner, or any other existing credential.
- No service-account key, no impersonation of the owner's credentials, and no `neonctl` API key for the agent.
- No new standing infrastructure and no scheduled job.
- No HTTP contract change.
- A mutating cloud agent is not in scope here: it is tracked as `IMP-055` (`cloud-operator-agent`); see Deferred follow-up.

## Affected repositories

`pf-base` (agent role, wrapper, hook, tests, runtime boundaries), `pf-improvements` (records and the `workflow.md` decision), and `pf-db` for slice 2 (a role script and grant matrix). The IAM identity is created by the owner outside any repository.

## Slices

1. Brief slice 1, GCP only: `pf-base` and IAM, outside the `pf-db` lane.
2. Brief slice 2, Neon: `pf-db` role script and matrix, after `IMP-052` and never in parallel with `IMP-044`.

The owner approved the GCP-only first cut, with Neon as a later slice. The plan's numbered items are "plan steps", a separate numbering from these brief slices.

## Current behavior

- The agents cannot run `gcloud` or `psql`; every GCP or Neon fact is gathered by the owner running a reviewed Cloud Shell or Neon shell script and pasting its sanitized output (`workflow.md`, "GCP access via Cloud Shell scripts").
- **Verified in the code (technical intake review):** `.claude/hooks/readonly_bash.py` lets an unknown agent type pass through without a check (around line 333).
- **Not verified (needs live evidence):** see the investigation checks in Blocking conditions item 6.

## Design decisions recorded from the intake review

The recommendation confirms or changes these.

- **GCP identity:** a dedicated user-managed service account. Only the owner holds token-creator on it. The owner mints a short-lived access token (about 1 hour) per session into a dedicated `gcloud` configuration directory outside the workspace. The agent only calls a reviewed wrapper that pins that directory and the token file and runs an allowlisted set of read verbs (`describe`, `list`, `get-iam-policy`, `logging read`, `scheduler describe`).
- **Hook:** blocks `auth`, `config`, `print-access-token`, `--impersonate-service-account`, `--account`, `--configuration`, `--access-token-file`, `--flags-file`, `--log-http`, and debug verbosity. The wrapper and the new hook go into the `coder_guard` `GUARD_FILES`. A Read-deny rule for the dedicated directory sits next to the existing `gcloud` rule. Token expiry fails clearly and never falls back to another credential.
- **Roles:** never basic Viewer. Narrow predefined viewer roles (Cloud Run, Cloud Scheduler, IAM security reviewer, logs viewer); switch to a custom role if review finds excess. Explicitly absent: secret value reads, `actAs` and token creation on other service accounts, Cloud Run invoke and job run, storage object reads, private data-access logs. Prefer a Cloud Logging log view limited to PF service logs.
- **Control plane only:** the identity is never in `workload_policy`, never holds Cloud Run invoke on any PF service, and never sends `X-PF-*` headers. One documentation line is added to the `IMP-029` contract in a later slice, not now.
- **Neon:** SQL only through a dedicated login role created by a `pf-db` script (precedent: the existing runtime role scripts). No superuser, create-db, create-role, or bypass-RLS; connection limit 1 to 2; a statement timeout; `CONNECT` plus `SELECT` only on reference-domain tables and `alembic_version`; no `SELECT` on any income or user table. Approximate counts come from `pg_stat_user_tables`; exact payroll counts only through reviewed aggregate-only views (a later `pf-db` migration, deferred unless needed). Pre-approved query files through the wrapper are a second layer, not the boundary: a hook cannot stop a `SELECT`, grants are the control.
- Logs are untrusted evidence and may contain personal data; filter to named logs and fields.

## Constraints

- Hooks are best-effort; IAM and database grants are the real boundary.
- Public repository: no account ID, project ID, service-account email, token, or connection string in any record or output.
- Never in parallel with `IMP-054`: both change `.claude/hooks/readonly_bash.py`, `.claude/settings.json`, `.agents/catalog.yaml`, the orchestrator roster, `runtime-boundaries.md`, and `scripts/sync-agents.py`.
- The Neon slice (brief slice 2, plan steps 6 and 7) never runs in parallel with `IMP-044` (`pf-db` lane) and only after `IMP-052`.
- Guard files (`.claude/hooks/readonly_bash.py`, `coder_guard.py`, `.claude/settings.json`, `.claude/agents/pf-coder.md`, and the hook tests) cannot be written by `pf-coder` (`docs/agents/hardening-status.md`). Those edits are marked [OP]: the owner applies them, or the main session applies them only after the owner explicitly and narrowly opens the guard for that slice (as was done for the `IMP-029` runner tests). `pf-coder` does only the non-guard files.

## Blocking conditions (from the technical intake review)

1. `IMP-053` always lands the fail-closed fix for the unknown-agent pass-through in `.claude/hooks/readonly_bash.py` (or a drift test requiring every Bash-capable agent to carry its own guard), and it goes first. `IMP-054` only verifies it is present.
2. New hooks and wrappers go into `GUARD_FILES`.
3. No service-account key, no owner impersonation, no `neonctl` API key.
4. Basic Viewer is never granted, no Cloud Run invoke, never in `workload_policy`.
5. The agent is NOT generated for Code Puppy until enforcement exists there. `scripts/sync-agents.py` generates every role for both runtimes, so a per-runtime exclusion is needed.
6. Live investigation checks before the decision gate: PUBLIC grants on tables; PUBLIC `CREATE` on schema `public` (Postgres version); `pf-db` default privileges for the new role; the service-account key policy; log retention (the default is probably 30 days, so the 2026-12-05 logs may expire around early January 2027).
7. The brief must decide what happens to the write-mode Neon MCP connector that agent sessions can see: deny it for PF agents or narrow it to read-only. Owner direction 2026-12-14: restrict it to read-only for PF agents (leaning to deny); the exact setting is verified and decided in plan step 1, since it is today an unguarded mutating path.
   **Decided 2026-12-18 (owner): deny the write-mode Neon MCP connector for PF agents.** It is not narrowed to read-only; read access to Neon goes only through the dedicated login role of slice 2. The enforcement (a deny rule for the connector's tools in `.claude/settings.json`, a guard file, [OP]) is a step of the plan; until it is applied the connector remains an unguarded mutating path.
8. Serialize with `IMP-054` in `pf-base`.

## Acceptance criteria

1. The agent returns the order-0 facts for GCP (and for Neon after slice 2) without the owner running a script.
2. It re-checks the `run.invoker` holders and the latest scheduled-run outcome of the `IMP-029` scheduler job without the owner running a script (names only). B2 itself is closed earlier through a Cloud Shell script.
3. A write probe that would otherwise succeed fails provider-side: a GCP update of a service's labels returns `PERMISSION_DENIED`; a Neon `INSERT` into an existing reference table returns permission denied (a temporary table or a missing table proves nothing).
4. A Neon read of an existing payroll table returns permission denied for that table, plus a privilege check across all tables.
5. Roles and grants are listed in sanitized form, none owner, admin, or runtime.
6. Every new or changed hook is probed live with each agent type, including an unknown agent type getting the full check, not only unit tests.
7. No account ID, project ID, or service-account email appears in any repository, record, or output.
8. `workflow.md` states when the agent is used and when Cloud Shell remains the fallback.
9. Invoke holders checked on every PF service show the new identity is absent.

## Rollout order and rollback

Rollout (one order, same as the plan): (1) the contract of what may be read plus the `workflow.md` decision; (2) the live investigation checks; (3) brief slice 1, GCP: the owner snapshots the current IAM policy and creates the service account and bindings, then the `pf-base` agent, wrapper, hook, and tests, then the GCP probes; (4) brief slice 2, Neon: the `pf-db` role script and matrix pull request, the owner runs it and checks effective privileges, then the Neon probes.

Rollback: revert the `pf-base` pull request; remove the IAM bindings and delete the service account; revoke the grants, drop the role, and invalidate its password. No data changes. The plan lists the exact reverse steps, checked against the snapshot.

## Security trigger groups

Agent and tooling config; identity and access; data access; secrets and configuration; outbound and host access; observability.

## Cost

$0 recurring (an IAM identity and a Neon role). One-time effort about 1 to 2 days per slice (inferred, to be sized). Cheaper alternative considered: keep Cloud Shell scripts, with the owner as courier.

## Residual risk

The agent runs as the same OS user as the owner, whose broader credentials exist on the machine. Hooks are best-effort; IAM and database grants are the real boundary. A leaked agent token exposes only read-only metadata for about an hour. Accepted risk, owner.

## Deferred follow-up

`IMP-055` `cloud-operator-agent` (a mutating `gcloud` agent through an impersonated, narrowly scoped service account; Level L, unranked, Issue pf-base#116): reopened by the owner on 2026-12-14 after the first intake recommended reviewed scripts instead. It reuses this agent's wrapper pattern and post-state verification, so it restarts its intake only after `IMP-053` is accepted and `IMP-054` is released. Neon is a later slice.

## Debt with owners

- Code Puppy has no hook for any agent: `pf-base`, owner.
- Neon grant-matrix drift: every new reference table needs an explicit grant and no payroll table may get one: `pf-db`.
- Wrapper and verb allowlist maintenance: `pf-base`.
- Same-OS-user credential residual: accepted risk, owner.

Discovered in: `IMP-029` (the B2 and `run.invoker` evidence round-trips), 2026-12-14.

## Amendments

- 2026-12-18 (decision gates; the brief stays frozen, this reads with the criteria above):
  - Scope of the first delivery: slice 1 (GCP) with the core read set only (Cloud Run, Cloud Scheduler, IAM policies, PF service logs). The tier 2 reads (API Gateway, Artifact Registry, Secret Manager and Parameter Manager metadata) are cut; Admin Activity audit reads are deferred to `IMP-055`; Cloud Shell stays the fallback for both. Slice 2 (Neon) is deferred to a separate owner decision after slice 1 is accepted; the Neon halves of criteria 3 and 4 apply only if it proceeds.
  - Criterion 3, GCP half: the probe is run by the owner directly against the provider with the agent's own token, and a refusal from the wrapper proves nothing about IAM. It is `testIamPermissions` on the project, one service and the account itself with the whole excluded list (the answer must be empty), plus one harmless real write that the owner's account would succeed at and the agent's token must be denied (updating the description of the new service account itself). The update of a Cloud Run service's labels is dropped because a failed denial would create a revision.
  - Neon connector (blocking condition 7): the denial is a deny rule in the project settings, shipped in the first `pf-base` pull request with the unknown-agent fix, and probed live (main session, a built-in subagent, a PF agent, and a negative control with another connector). If the rule does not bind a claude.ai connector, the fallback is disconnecting it at account level; the environment setting that disables every claude.ai connector is not used.
