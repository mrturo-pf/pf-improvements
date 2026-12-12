# Recommendation: multi-user identity and workspaces

Date: 2026-12-01  
Status: approved; implemented and deployed; owner acceptance recorded on 2026-12-12 (see `plan.md`, section 11); release pending the closeout merge; see the implementation amendment at the end. Original approval metadata was not recorded and is unknown
Level: L

## Approved recommendation

Use **Google Cloud Identity Platform** for managed authentication and identity proof, and
require a verified authentication context for all business endpoints. Implement a dedicated
`pf-svc-user` as the sole owner of PF user profiles, workspaces, and
membership behavior. Add `USR_USER`, `USR_WORKSPACE`, `USR_WORKSPACE_MEMBER`,
`USR_WORKSPACE_INVITATION`, `USR_REGISTRATION_ALLOWLIST`, and
`USR_IDENTITY_ACTION_OUTBOX` through `pf-db`, with membership administration represented by
an administrator flag on the active membership row. This gives one source of truth and makes the no-empty-workspace and no-
empty-admin rules enforceable in one transaction boundary. Link `USR_USER` to the
Identity Platform `uid` (or equivalent stable provider subject), never to a password or
credential stored by PF.

Use Google Sign-In as the only initial provider within Identity Platform's published
no-cost allowance, currently up to 50,000 monthly active users. Do not enable email/password,
SMS, SAML/OIDC federation, or other providers in the initial release. MFA and additional
providers are future decisions requiring a separate cost and security review. Firebase
Authentication Spark is no longer the selected fallback for this task.

Require authentication for all business endpoints by default. Keep `pf-svc-reference` and all `REF_` tables global. Do not add identity or workspace
columns there. Every reference business endpoint requires authentication, but the
authenticated user must not change the global reference-data result unless a future contract
explicitly says so. The proxy liveness endpoint may be public; backend health is reachable
only by native Cloud Run probes and is not publicly invokable.
In `pf-svc-income`, add a required user ownership relationship to every
`INC_` entity and require authenticated user context on every endpoint. Do not use a
workspace as an authorization shortcut yet: workspace membership is prepared for future
sharing, while current income data remains individually owned.

## Approved policy decisions

- Keep registration closed during rollout. Store approval separately in
  `USR_REGISTRATION_ALLOWLIST`, keyed by normalized email and requiring
  `email_verified=true`. Normalize by trimming surrounding spaces and converting to lowercase;
  do not remove dots or plus suffixes. Provision `USR_USER` just-in-time only when the
  normalized verified email has an active allowlist entry; the legacy owner is represented
  by the first entry. Workspace invitations do not grant registration approval; unknown
  Google identities are rejected.
  Revoking an allowlist entry blocks only new registration and never deactivates an existing
  user.
- Treat the Identity Platform `uid` as the stable identity key; do not use email as the
  primary key.
- Validate authentication at API Gateway and at `pf-svc-gateway-proxy`; do not trust
  arbitrary user ID headers. API Gateway validates JWT but does not provide custom
  authorization callouts or decision caching. `pf-svc-gateway-proxy` reads and revalidates
  the user token from `X-Forwarded-Authorization`, performs idempotent JIT upsert/status
  through private `pf-svc-user`, caches status for at most 60 seconds, and forwards trusted
  context. API Gateway is the only invoker of the proxy; backends accept traffic only from
  the proxy's Cloud Run service identity and `pf-svc-user` business endpoints are reached
  through the proxy. Services do not read `USR_` directly. Disabling a user also disables
  the Identity Platform user and revokes refresh tokens. The upsert reads first, inserts
  only when absent, and never changes an existing lifecycle state.
- Allow authenticated users to create a workspace; atomically make the creator its first
  member and administrator.
- Expose self-deactivation only. Require an explicit confirmation field and recent
  authentication (`auth_time` no older than 5 minutes) before deactivation. Workspace admins
  manage memberships but cannot deactivate identities; there is no system-admin API role in
  this release. Emergency disablement uses the Cloud Run Job with a required successor when
  other active members remain and the target is the only admin. Recovery requires the future
  reactivation flow; this version provides no recovery endpoint.
- Permit only administrators to manage membership and roles; reject removal or demotion of
  the last member or administrator.
- Use logical user deactivation and preserve financial ownership; do not auto-transfer data.
  A disabled user is not an active member or administrator. If the user is the sole member,
  the workspace may be explicitly archived in the same transaction; if other active members
  remain, administration must be transferred and the workspace must not be archived merely
  because that admin is deactivated. Every service rejects trusted context marked disabled;
  the proxy cache bounds the stale-token window to at most 60 seconds.
- Remove API Keys from the user authentication flow after a bounded compatibility period.
  Migrate existing reference consumers and Postman first, then enforce JWT-only access.
- Keep reference data global and require authentication for business endpoints, using a
  temporary JWT/API-Key compatibility phase for existing consumers. Legacy consumers use a
  closed scope list: `REFERENCE_ONLY` reaches only reference, and `INCOME_ONLY` reaches only
  pre-constraint income. The scopes are exclusive; each wrong-service combination is rejected.
  In steady-state `USER_ONLY`, all legacy income requests are rejected; `LEGACY_ONLY` is the
  temporary exception for the existing `INCOME_ONLY` client.
- Keep income individually owned; workspace membership does not grant income access yet.
  `INC_*.USER_ID` uses a physical `pf-db` foreign key to `USR_USER` with `ON DELETE RESTRICT`;
  the FK enforces integrity without allowing income to read `USR_` tables.
  During transition, before ownership-aware income is deployed, the proxy uses configurable
  `LEGACY_ONLY` policy: it blocks JWT contexts from income and permits `LEGACY_NO_USER` only
  for the dedicated existing income client. After backfill and ownership-aware deployment,
  it switches to `USER_ONLY`: income accepts JWT ownership and rejects `LEGACY_NO_USER`.
  Rollback to legacy income is allowed only before the `NOT NULL`/FK constraint phase and
  only while every `INC_` row belongs to the legacy owner. Once constraints are enforced,
  legacy income cannot write `USER_ID`; recovery uses `INCOME_BLOCKED` followed by a
  forward-fix ownership-aware deployment. Freeze new allowlist entries during observation.
- Let administrators invite by normalized email without exposing a user-search endpoint or
  registration status. Return a generic response, and require the invitee to sign in with a
  verified JWT email matching the invitation and accept before membership becomes active.
  Pending invitations are stored separately and do not count as members or administrators.
  Invitations expire after 7 days; acceptance checks expiry and marks the invitation
  `EXPIRED` lazily. A scheduled cleanup job is optional and not required for correctness.
  Self-join is not enabled initially.
- Interpret workspace deletion as archival. An administrator may archive a workspace, which
  blocks new membership and business use while preserving membership/audit history; physical
  deletion is not part of the initial release. Archiving revokes all `PENDING` invitations;
  accepting an invitation for an archived workspace is rejected.

## Recommended delivery slices

1. Implement the approved identity, registration gate, authentication, deactivation, and
   legacy-owner policy.
2. Create `pf-db` migrations and least-privilege grants for the new `USR_` schema.
3. Build `pf-svc-user` APIs and transaction-safe membership operations. Deploy the dedicated
   Cloud Run Job and Cloud Scheduler outbox schedule; give the Job its own Neon role,
   Identity Platform permission, manual execution IAM, and audit trail. Use the same Job for
   parameterized emergency disablement.
4. Build and deploy `pf-svc-gateway-proxy`; configure API Gateway as its only invoker,
   restrict backend invokers to the proxy identity, and keep introspection as an
   application-internal route not published through API Gateway.
5. Expose public proxy liveness and use native Cloud Run probes for backend health, and
   update Postman/reference consumers for JWT while retaining bounded API-Key compatibility.
   During this phase, block JWT income; `REFERENCE_ONLY` consumers remain scoped to reference
   and only the `INCOME_ONLY` consumer can use legacy income.
6. Require the legacy owner to complete Google Sign-In and run the initial backfill while
   `USER_ID` remains nullable and income stays in `LEGACY_ONLY`.
7. Migrate and validate the existing income client to send Google JWT user context while
   income remains blocked for JWT under `LEGACY_ONLY`.
8. Set `INCOME_BLOCKED`, run the delta backfill for rows written after the initial backfill,
   verify no null ownership, deploy ownership-aware income, and switch to `USER_ONLY`.
9. Observe with the allowlist limited to the legacy owner; this is the real rollback window
   while `USER_ID` remains nullable. Then apply the FK as `NOT VALID`, validate it, add and
   validate a `USER_ID IS NOT NULL` CHECK, apply `NOT NULL` using the validated CHECK, and
   drop the CHECK; after that, use only forward-fix recovery. Retire API Keys and complete the
   final validation gate before opening registration or adding identities.

## Transition and rollback safety

The proxy income policy and the income revision are separate deployment/configuration units.
Before the `NOT NULL`/FK constraint phase, a rollback first sets the proxy policy to
`INCOME_BLOCKED`, which rejects both JWT and `LEGACY_NO_USER` traffic. The income client
switches to `AUTH_MODE=API_KEY` and keeps the `INCOME_ONLY` key active. While traffic is
blocked, verify that every `INC_` row belongs to the legacy owner. If the check passes,
deploy the legacy income revision and then set `LEGACY_ONLY`. The ownership-aware cutover
then uses `INCOME_BLOCKED` for the delta backfill, deploys the new revision, switches the
client back to `AUTH_MODE=JWT`, and switches to `USER_ONLY`; only after observation are the
FK and `NOT NULL` constraints applied. After constraints are enforced, legacy income cannot
write `USER_ID`; recovery uses `INCOME_BLOCKED` followed by forward-fix with `USER_ONLY`.
This ordering ensures the old income version is never exposed to JWT contexts or multi-user
data.

## Why this design

- Managed Identity Platform authentication avoids building credential storage and login
  flows while keeping application authorization in PF.
- A dedicated service keeps authentication/membership policy out of domain services.
- A membership table supports zero-to-many workspaces per user and many-to-many sharing.
- An administrator flag on membership prevents an admin who is not a member.
- Transactional membership changes protect aggregate invariants under concurrency.
- Deferring workspace links on not-yet-existing financial tables avoids speculative schema
  and authorization rules.
- Treating `pf-postman` as a release consumer keeps the public request catalog aligned with
  the new API contract without placing credentials or production data in the repository.

## Guardrails and rollback

Reject ambiguous legacy ownership, do not default it to an arbitrary account, and do not
leave the final `USER_ID` nullable to avoid migration work; it is nullable only during the
staged backfill/cutover/observation window. Self-deactivation is irreversible in this
release; accidental deactivation requires the future reactivation workflow and must be
protected by explicit confirmation and recent authentication. Roll out additively: deploy identity and
backfill support, create/link the legacy user, then run the initial backfill, activate
`INCOME_BLOCKED`, run the cutover delta backfill, deploy
ownership-aware income, switch to `USER_ONLY`, observe, and only then enforce constraints.
If validation fails before the constraint phase, restore the prior income deployment; after
constraints are enforced, do not deploy legacy income and use forward-fix from
`INCOME_BLOCKED`/`USER_ONLY`. Preserve additive user data for diagnosis. No rollback may
delete users, memberships, or financial records.

## Cost and security impact

Identity Platform can remain within its published free allowance for a small Tier 1
provider deployment; actual cost must be checked against provider, MAU, SMS, and federation
usage. The extra Cloud Run proxy hop adds latency and possible cold-start time. With
`min-instances=0` its idle compute cost remains near zero, at the cost of that cold-start
tradeoff. The new service and tables add modest runtime and database cost. The design reduces the
risk of cross-user data exposure by requiring explicit user ownership. Least-privilege
service identities, trusted user-context propagation, audit events for membership changes,
and no secret values in improvement artifacts are mandatory.

## Implementation amendment (2026-12-11)

The staged transition mechanism described above (`AUTH_MODE`, the `LEGACY_ONLY`, `USER_ONLY`, and
`INCOME_BLOCKED` income policies, and a rollback that reopens legacy income before the constraint
phase) was **never implemented**. What was built and deployed: ownership-aware income that trusts
the context produced by `pf-svc-gateway-proxy`, the staged `pf-db` ownership migrations through the
`NOT NULL` phase (0026 to 0028, with 0029 and 0030 later), retirement of the API key, and a
fail-closed user-context middleware in `pf-svc-income` (PR #66, with no runtime switch). The
recovery path that actually exists is rolling a service back to its previous Cloud Run revision or a
forward fix; after the constraints were applied no legacy rollback is possible, as designed. Wherever
this record names `INCOME_BLOCKED`, `LEGACY_ONLY`, or `AUTH_MODE` as a recovery or transition
control, read it as the intended design that was not built. The design decision itself
(individually owned income, Identity Platform JWT, proxy-produced trusted context) did not change.

Rollback note (2026-12-12): the `downgrade` of migrations 0026 and 0027 drops the `USR_` tables and the
`USER_ID` columns without any guard, which contradicts the guardrail above that no rollback may delete
users or financial records. They must never be run against production; the guarded `downgrade` of 0030
is the model to follow. The safe revisions to roll back to are in
`evidence/rollback-safe-revisions-2026-12-12.md`.
