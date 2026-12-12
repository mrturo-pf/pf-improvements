# Brief: multi-user identity and workspaces

Date: 2026-12-01  
Status: approved and implemented; deployed to production; owner acceptance recorded on 2026-12-12 (see `plan.md`, section 11); release pending the closeout merge. Original approval metadata was not recorded and is unknown
Level: L  
Scope: introduce `pf-svc-user`, extend the existing `pf-svc-gateway-proxy`, use Identity Platform authentication, enforce user-scoped income data, and prepare shareable workspaces.

## Objective

Evolve PF from a single-user system to a multi-user system without coupling reference
information to identity or workspace membership. Add a dedicated `pf-svc-user` service
for user and workspace management, and establish the ownership boundary required for
future sharing of financial data.

## Approved decisions

- Google Cloud Identity Platform is the authentication authority.
- The initial authentication provider is Google Sign-In only; email/password, SMS, SAML,
  OIDC federation, and other providers are out of scope for the initial release.
- Registration approval is separate from workspace invitations and is stored in
  `USR_REGISTRATION_ALLOWLIST` by normalized, verified email; email is not a user primary key.
- Authenticated clients use a validated Identity Platform JWT; its stable `uid` maps to
  `USR_USER`. Registration is closed initially: only identities with an active
  `USR_REGISTRATION_ALLOWLIST` entry may be provisioned just-in-time on first valid Google
  login; the legacy owner is the first such entry.
- API Keys are not the end-user authentication mechanism and will be removed from the
  authenticated business flow after compatibility migration. The temporary legacy path
  accepts only a closed list of API Gateway consumers/keys with explicit scopes; arbitrary
  API Keys are rejected.
- Gateway and services validate the authentication context; services do not trust a
  caller-supplied user ID header.
- All business endpoints require authentication by default, including global reference
  endpoints. The proxy liveness health endpoint may be public; backend health is reachable
  only by native Cloud Run probes and is not publicly invokable.
- User deletion is replaced by logical deactivation; physical deletion is not supported and
  financial ownership is not transferred automatically. The initial API exposes confirmed
  self-deactivation only, requiring recent authentication; workspace admins do not
  deactivate identities and no system-admin API role is introduced. Recovery requires a
  future reactivation flow.
- Open Google registration is disabled during rollout and remains disabled until the final
  validation gate. The allowlist contains only the legacy owner until constraints are applied,
  API Keys are retired, and the final validation gate passes; unknown identities are rejected
  rather than provisioned.
- Authentication does not imply a user/workspace relationship in every domain.

## Required behavior

1. `pf-svc-user` owns user accounts, registration approval, workspaces, workspace membership,
   membership administration, and the private user-status/introspection contract consumed by
   the proxy.
2. `pf-svc-gateway-proxy` validates user context, performs bounded status caching, and is
   the only component allowed to invoke the protected backend services.
3. The proxy invokes `pf-svc-user`'s introspection/upsert operation. `pf-svc-user` alone
   validates the active registration allowlist and performs idempotent just-in-time
   provisioning; the first valid login inserts `USR_USER` as `ACTIVE`. It never changes the
   state of an existing user.
4. Every table owned by `pf-svc-user` uses the `USR_` prefix, including
   `USR_REGISTRATION_ALLOWLIST`.
5. A user may belong to zero, one, or any number of workspaces.
6. A workspace must always have at least one member and at least one administrator.
7. Workspace invitations store normalized invitee email; acceptance requires a matching
   `email_verified=true` JWT email, and pending invitations do not count as memberships.
8. A disabled user is not an active member or administrator for workspace invariants; normal
   deactivation requires admin transfer unless the user is the sole workspace member, when
   archival may occur atomically.
9. An administrator must also be a member of the same workspace; one member may be the
   sole administrator, or several members may administer it.
10. `pf-svc-reference` and `REF_` tables remain independent of users and workspaces.
11. Every `pf-svc-income` operation and every `INC_` row must identify exactly one user;
    income data may not be orphaned or shared through a workspace in this phase.
12. Workspace relationships for future financial tables are intentionally deferred until
    those tables exist. Current associations are only user-to-user/identity associations.

## Non-objectives

- Do not add workspace foreign keys to `REF_` tables.
- Do not leave `INC_` ownership nullable after the constraint phase, or silently assign
  rows to a default user; `USER_ID` is nullable only during the staged backfill, cutover,
  and observation window.
- Do not define future financial tables that have not yet been approved.
- Do not implement user reactivation in the initial release; it requires a separate
  authorization and lifecycle design.
- Do not make workspace membership a requirement for creating a user.
- Do not expose user search by email or registration-status disclosure; invitation responses
  must not reveal whether an email belongs to an existing PF user.

## Acceptance criteria

1. The approved design identifies the `pf-svc-user` boundary, its cross-service contracts,
   and the approved GCP authentication provider: Identity Platform with Google Sign-In.
2. The proposed `USR_` schema enforces membership and administrator invariants transactionally.
3. The migration strategy accounts for existing single-user income data and rejects ambiguous
   ownership rather than guessing.
4. Income read/write authorization is user-scoped, with workspace sharing explicitly absent.
5. Reference endpoints and tables remain unchanged in their identity/workspace behavior.
6. All business endpoints require authenticated Identity Platform context; authentication does not imply a user/workspace foreign key in every domain.
7. `pf-svc-gateway-proxy` invokes `pf-svc-user`'s idempotent introspection/upsert so the first approved user is provisioned, fails closed when `pf-svc-user` is unavailable, and protects the IAM boundaries to proxy and backends.
8. Income transition policy is deployable separately from proxy code: `LEGACY_ONLY` before
   ownership-aware income and `USER_ONLY` after it. Rollback to legacy income is allowed only
   before the `NOT NULL`/FK constraint phase and only if every `INC_` row belongs to the
   legacy owner; after the constraint is enforced, recovery uses `INCOME_BLOCKED` followed by
   forward-fix with `USER_ONLY`. The constraint is applied only after the ownership-aware
   cutover and observation window.
9. API, database, authorization, migration, Postman contract, proxy, and rollback tests are defined before coding.
10. The `pf-postman` collection and environments cover the approved `pf-svc-user` contract and user-scoped income scenarios without committed credentials.
