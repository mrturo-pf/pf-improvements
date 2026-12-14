# Brief: mutation script workflow

Date: 2026-12-14

Status: proposed; deferred until the revisit trigger is met (registered at the owner's request; intake review of 2026-12-14 done: product DEFER, technical DEFER and REFRAME; reframed with the owner's agreement)

Level: M

Scope: Mutating GCP and Neon operations keep the owner as executor, but each one ships as a reviewed script with a paired rollback script and a dry-run, and the `IMP-053` read-only agent verifies the post-state, so the owner stops being the courier of verification results.

Related artifacts: `records/IMP-053-cloud-read-agent/brief.md` (the read-only agent that verifies the post-state); `records/IMP-054-git-operations-agent/brief.md` (same separation principle); `workflow.md` (Cloud Shell scripts section, lines about mutating scripts and the Neon equivalent)

Approved: pending

Superseded-by: none

Type: security

## Objective

Every mutating cloud operation is a reviewed script that the owner runs (the owner remains the executor and the decision maker), with a paired rollback script whose hash is recorded in the plan, a dry-run or diff step before the `y/N` confirmation, and a post-state check performed by the `IMP-053` agent. No new mutating identity is created.

## Non-objectives

- No agent that mutates cloud: see "Rejected alternative".
- No new credential, service account, or standing permission.
- No Neon migrations, grants, or roles: these stay as reviewed `pf-db` scripts that the owner runs (`pf-db` owns the role and grant matrix).
- No change to deploy approval: manual deployment approval stays with the owner (root `AGENTS.md`).

## Affected repositories

`pf-improvements` (`workflow.md` and a script template) and, only if the template lives there, `pf-base`. To be confirmed at the restart of the intake.

## Revisit trigger (blocks any work)

1. `IMP-053` is accepted by the owner (the post-state check depends on it).
2. Evidence of demand: a measurable count of mutating Cloud Shell scripts the owner ran after `IMP-053`, taken from the `IMP-053` and `IMP-029` records. If there are none, close `IMP-055` as non-actionable.

## Constraints

- Not registered in the Project and no Issue until the trigger is met and the intake is restarted and approved.
- It must not displace `IMP-045` or the security and recovery items of orders 7 to 14 in `portfolio-roadmap.md`.
- Never run in parallel with `IMP-053` or `IMP-054` if any `pf-base` file is touched.
- Public repository: no account ID, project ID, service-account email, token, or connection string in any artifact.

## Acceptance criteria (starting set)

1. Each mutating script has a paired rollback script, and the rollback was exercised once against a probe resource.
2. A dry-run or diff step runs before the `y/N` confirmation.
3. After a mutation, the `IMP-053` agent confirms the expected post-state without the owner pasting results.
4. Write probes target something that would otherwise succeed (a probe resource, not a missing one).
5. Each run leaves a sanitized `summary.md`.
6. `workflow.md` states when this flow is used.
7. No account ID, project ID, service-account email, token, or connection string appears in any artifact.

## Rejected alternative: cloud operator agent (mutating, per-command approval)

Rejected at the intake review of 2026-12-14. Reasons (technical review; not verified live):

- The approved command cannot be bound to the executed command with the hook model: the agent runs as the owner's OS user and can write any approval file, hash, or nonce. A binding needs a credential minted per operation by the owner, which is nearly this workflow.
- Few operations can be bounded by provider IAM alone. Not boundable: `setIamPolicy`, Cloud Run service updates, Scheduler target or OIDC changes, service accounts and keys, Secret Manager writes, Neon grants and roles. Possibly boundable: Scheduler pause and resume with a custom role (a low-value first slice for a Level L).
- An access token cannot be limited to one operation or resource; per-class limits need one service account per class, and a mutating token on disk is readable by other processes of the same user.
- Neon writes conflict with `pf-db` ownership of the role and grant matrix and with the `IMP-044` and `IMP-049` lanes.

Revisit only with a token custody design in which a mutating credential is not readable by agent-runtime processes other than the wrapper (a different OS user, or a credential minted per operation by the owner), plus `IMP-054` released. It would need its own intake, cost, and the cheaper alternative (this workflow).

## Cost

$0 recurring. Effort about 0.5 to 1 day (inferred, to be sized at the intake restart). Cheaper alternative: keep the current manual Cloud Shell flow as is.

## Residual risk

Low: no new identity. The owner remains the executor. The same-OS-user residual of the `IMP-053` token is accepted there.

Discovered in: `IMP-053` intake review, 2026-12-14. Registered 2026-12-14 at the owner's request; reframed after the intake review the same day.
