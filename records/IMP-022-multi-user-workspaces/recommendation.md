# Recommendation: multi-user identity and workspaces

Date: 2026-12-01  
Status: approved; implementation pending  
Level: L

## Approved recommendation

Use **Google Cloud Identity Platform** for managed authentication and identity proof, and
require a verified authentication context for all business endpoints. Implement a dedicated
`pf-svc-user` as the sole owner of PF user profiles, workspaces, and
membership behavior. Add `USR_USER`, `USR_WORKSPACE`, `USR_WORKSPACE_MEMBER`,
`USR_WORKSPACE_INVITATION`, and `USR_REGISTRATION_ALLOWLIST` through `pf-db`, with
membership administration represented by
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
columns there. Reference endpoints may require authentication, but the authenticated user
must not change the global reference-data result unless a future contract explicitly says so.
In `pf-svc-income`, add a required user ownership relationship to every
`INC_` entity and require authenticated user context on every endpoint. Do not use a
workspace as an authorization shortcut yet: workspace membership is prepared for future
sharing, while current income data remains individually owned.

## Approved policy decisions

- Keep registration closed during rollout. Store approval separately in
  `USR_REGISTRATION_ALLOWLIST`, keyed by normalized email and requiring
  `email_verified=true`. Normalize by trimming surrounding spaces and converting to lowercase;
  do not remove dots or plus suffixes. Provision `USR_USER` just-in-time only for the legacy
  owner or an explicitly approved allowlist identity on first valid Google login. Workspace
  invitations do not grant registration approval; unknown Google identities are rejected.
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
- Permit only administrators to manage membership and roles; reject removal or demotion of
  the last member or administrator.
- Use logical user deactivation and preserve financial ownership; do not auto-transfer data.
  A sole workspace administrator cannot be deactivated until another member is promoted,
  or the affected workspace is explicitly archived in the same transaction. Every service
  rejects trusted context marked disabled; the proxy cache bounds the stale-token window
  to at most 60 seconds.
- Remove API Keys from the user authentication flow after a bounded compatibility period.
  Migrate existing reference consumers and Postman first, then enforce JWT-only access.
- Keep reference data global and require authentication for business endpoints, using a
  temporary JWT/API-Key compatibility phase for existing consumers. In steady-state
  `USER_ONLY`, a legacy API-Key request carries `LEGACY_NO_USER` and income/user/workspace
  business endpoints reject it; the explicitly documented `LEGACY_ONLY` transition is the
  temporary exception for the existing income client.
- Keep income individually owned; workspace membership does not grant income access yet.
  During transition, before ownership-aware income is deployed, the proxy uses configurable
  `LEGACY_ONLY` policy: it blocks JWT contexts from income and permits `LEGACY_NO_USER` only
  for the dedicated existing income client. After backfill and ownership-aware deployment,
  it switches to `USER_ONLY`: income accepts JWT ownership and rejects `LEGACY_NO_USER`.
  Rollback to legacy income is allowed only while every `INC_` row belongs to the legacy
  owner. Once another user's row exists, rollback is prohibited and recovery uses a
  forward-fix ownership-aware deployment. Freeze new allowlist entries during observation.
- Let administrators invite existing PF users. Every membership after initial workspace
  creation requires invitee acceptance; pending invitations are stored separately and do
  not count as members or administrators. Invitations expire after 7 days; acceptance checks
  expiry and marks the invitation `EXPIRED` lazily. A scheduled cleanup job is optional and
  not required for correctness. Self-join is not enabled initially.
- Interpret workspace deletion as archival. An administrator may archive a workspace, which
  blocks new membership and business use while preserving membership/audit history; physical
  deletion is not part of the initial release. Archiving revokes all `PENDING` invitations;
  accepting an invitation for an archived workspace is rejected.

## Recommended delivery slices

1. Implement the approved identity, registration gate, authentication, deactivation, and
   legacy-owner policy.
2. Create `pf-db` migrations and least-privilege grants for the new `USR_` schema.
3. Build `pf-svc-user` APIs and transaction-safe membership operations.
4. Build and deploy `pf-svc-gateway-proxy`; configure API Gateway as its only invoker and
   restrict backend invokers to the proxy identity.
5. Expose authenticated health through the proxy and update Postman/reference consumers for
   JWT while retaining bounded API-Key compatibility. During this phase, block JWT income
   and allow `LEGACY_NO_USER` only to the existing income client.
6. Require the legacy owner to complete Google Sign-In, backfill and validate all `INC_`
   rows, then deploy ownership-aware income.
7. Open JWT access to income and reject `LEGACY_NO_USER`; validate reference isolation,
   cross-user denial, and migration rollback.
8. Retire API Keys, complete rollout observation, and keep the allowlist limited to the
   legacy owner until the final validation gate. Opening registration or adding identities
   requires a later explicit decision.

## Transition and rollback safety

The proxy income policy and the income revision are separate deployment/configuration units.
A rollback first sets the proxy policy to `INCOME_BLOCKED`, which rejects both JWT and
`LEGACY_NO_USER` traffic to income. While traffic is blocked, verify that every `INC_` row
belongs to the legacy owner. If the check passes, deploy the legacy income revision and
then set the proxy policy to `LEGACY_ONLY`. If the check fails, restore `USER_ONLY` and use
a forward-fix; once another user's row exists, legacy income is never safe. This ordering
ensures the old income version is never exposed to JWT contexts or multi-user data.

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
make `USER_ID` nullable to avoid migration work. Roll out additively: deploy identity and
backfill support, create/link the legacy user, backfill and validate income ownership, then
enforce required constraints and switch traffic. If validation fails, stop before the
constraint phase and restore the prior income deployment; preserve any additive user data
for diagnosis. No rollback may delete users, memberships, or financial records.

## Cost and security impact

Identity Platform can remain within its published free allowance for a small Tier 1
provider deployment; actual cost must be checked against provider, MAU, SMS, and federation
usage. The extra Cloud Run proxy hop adds latency and possible cold-start time. With
`min-instances=0` its idle compute cost remains near zero, at the cost of that cold-start
tradeoff. The new service and tables add modest runtime and database cost. The design reduces the
risk of cross-user data exposure by requiring explicit user ownership. Least-privilege
service identities, trusted user-context propagation, audit events for membership changes,
and no secret values in improvement artifacts are mandatory.
