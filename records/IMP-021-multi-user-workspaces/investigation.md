# Investigation: multi-user identity and workspaces

Date: 2026-12-01  
Status: approved design baseline  
Level: L

## Problem statement

The current ecosystem assumes one effective user. Introducing users by sprinkling a
nullable `USER_ID` into existing services would create ambiguous ownership, weaken
authorization, and make future workspace sharing difficult to reason about. Identity
and membership need a dedicated owner, while financial ownership must remain explicit.

## Ownership boundaries

| Area | Owner | Required behavior in this improvement |
|---|---|---|
| Users, workspaces, memberships, administrator roles | `pf-svc-user` | New service and `USR_` tables |
| Authentication context, status cache, backend routing | `pf-svc-gateway-proxy` | Extend existing proxy; validate context, provision users through introspection, and invoke protected backends |
| Schema definitions and migrations | `pf-db` | Own all DDL, constraints, backfill support, and grants |
| Reference data and `REF_` tables | `pf-svc-reference` / `pf-db` | No user or workspace relationship |
| Income/payroll and `INC_` tables | `pf-svc-income` / `pf-db` | Exactly one required user relationship per row and operation, with a physical FK to `USR_USER` |
| Future shared financial data | Owning future service/table | Workspace relationship designed when the table exists |
| HTTP request catalog and contract checks | `pf-postman` | Add approved user/workspace requests and user-scoped income coverage; keep secrets out of JSON |

The database owner and domain owner remain separate: `pf-db` defines the schema, while the
service owning a domain writes its domain data.

## Proposed `USR_` relational model

The following approved table names and ownership boundaries are implementation targets:

- `USR_USER`: stable internal user identifier, normalized identity attributes, lifecycle
  state, and timestamps. Authentication-provider subject values must be unique but are not
  secret material.
- `USR_WORKSPACE`: stable workspace identifier, name, lifecycle state, and timestamps.
- `USR_WORKSPACE_MEMBER`: active relationship between a user and workspace, with an
  administrator flag and membership timestamps. Only active memberships count toward
  workspace member/admin invariants.
- `USR_WORKSPACE_INVITATION`: pending/accepted/revoked/expired invitation addressed by
  `INVITEE_EMAIL_NORMALIZED`, with inviter, workspace, timestamps, and acceptance metadata.
  It does not require a pre-existing PF user. A pending invitation is not a membership and
  never counts toward workspace invariants.
- `USR_REGISTRATION_ALLOWLIST`: registration approval keyed by normalized email, with
  lifecycle, approval/revocation timestamps, and audit metadata. Normalize by trimming
  surrounding spaces and converting to lowercase; do not remove dots or plus suffixes.
  Revoking an entry blocks only new registration and never deactivates an existing user.
  It is separate from workspace invitations because a workspace invitation may target a
  not-yet-provisioned person, while registration approval still comes only from this table.
- `USR_IDENTITY_ACTION_OUTBOX`: durable disable/revoke actions with idempotency key, status,
  retry count, next-attempt timestamp, and audit timestamps. A Cloud Run Job retries failed
  Identity Platform operations after the database state is already disabled.

A workspace has no direct `ADMIN_USER_ID`; administration is a property of a membership.
This avoids two sources of truth and guarantees that an administrator is a member.
Database checks/triggers or an equivalent transaction-safe constraint strategy must enforce:

- unique `(workspace_id, user_id)` active membership;
- at most one pending invitation for the same
  `(workspace_id, invitee_email_normalized)`;
- accepting requires the authenticated JWT email with `email_verified=true` to normalize to
  exactly the invitation email;
- inviting an already active member returns the same generic response as any other invitation;
- invitations expire after 7 days; acceptance marks an expired invitation `EXPIRED` lazily;
- invitation acceptance creates/activates membership transactionally;
- archiving a workspace revokes all pending invitations;
- accepting an invitation for an archived workspace is rejected;
- the initial workspace creator is inserted directly as the first active member/admin;
- all later additions require administrator invitation and invitee acceptance; self-join is
  not enabled initially;
- disabled users are not active members or administrators for workspace invariants;
- no duplicate identity subject;
- normalized allowlist email is unique;
- revoking an allowlist entry does not change an existing `USR_USER` lifecycle state;
- a Google JWT must contain `email_verified=true` and its normalized email must have an
  active allowlist entry before an unknown `uid` can be inserted;
- the legacy owner is the first allowlist entry, loaded through migration/configuration
  before the backfill;
- a workspace cannot be created without its first member/admin in one transaction;
- deleting the last member is rejected;
- removing the last administrator is rejected;
- demoting or leaving the last administrator is rejected;
- a member can be an administrator without being the only administrator;
- physical user deletion is not supported; users are logically deactivated and retained;
- every `INC_*.USER_ID` has a physical foreign key to `USR_USER` with `ON DELETE RESTRICT`
  (no cascade), coordinated by `pf-db` and enforced without direct service reads of `USR_`.

A database constraint alone cannot express every aggregate invariant portably. The service
must use transactions and lock the workspace membership set when changing membership or
administrator state; the schema must add the strongest portable constraints available.

## Cross-service contract

`pf-svc-user` should expose identity and membership operations. Other services should receive
an authenticated stable user subject or internal user ID through a trusted gateway/service
contract, then authorize against that user. They must not query or write `USR_` tables as a
shortcut. The approved contract is:

1. API Gateway validates the Identity Platform JWT and invokes `pf-svc-gateway-proxy`.
   API Gateway has no custom authorization callout or configurable authorization-decision
   cache.
2. `pf-svc-gateway-proxy` validates the original user token/context and calls a private
   `pf-svc-user` status/introspection operation using service identity/IAM.
3. `pf-svc-gateway-proxy` reads the original user token from `X-Forwarded-Authorization`
   and validates it against Identity Platform. It does not use the API Gateway service
   account token as the end-user identity. It calls an idempotent `pf-svc-user` upsert/
   introspection operation. A missing `uid` is inserted as `ACTIVE` only when the identity
   has an active `USR_REGISTRATION_ALLOWLIST` entry; the legacy owner is represented by the
   first such entry. Otherwise registration is rejected. The operation reads first and inserts only when absent, and never changes
   the state of an existing user. It caches the active/disabled result for at most 60 seconds
   and forwards only a trusted user context to backend services.
4. `pf-svc-income` and `pf-svc-reference` accept traffic only from the proxy's Cloud Run
   service identity. The proxy-generated context is trusted because direct backend access
   is denied by Cloud Run IAM; services still validate the context shape and apply domain
   authorization. They do not read `USR_` tables directly. API Gateway is the only allowed
   invoker of the proxy; `pf-svc-user` business endpoints are also reached through the proxy.
5. The private introspection/upsert route is an application-internal route that is not
   published in API Gateway and is callable only by the proxy's authenticated internal
   request path. The same Cloud Run IAM identity protects the `pf-svc-user` service as a
   whole; route separation is enforced by application routing, not per-route IAM.
6. `pf-svc-user` first marks a user disabled in the database, which the proxy respects within
   the cache bound, then enqueues an idempotent Identity Platform disable/revoke action.
   A Cloud Run Job, scheduled by Cloud Scheduler, processes the outbox with direct Neon
   access and retries failures; it does not invoke `pf-svc-user` over HTTP. The same Job
   logic is the only approved path for manual operational disablement, preserving workspace
   invariants. Its service account receives the approved Identity Platform administration
   permission (for example, the project-scoped `roles/identitytoolkit.admin`, subject to
   least-privilege validation).

API keys must not be treated as the end-user identity; when the caller is a person, the
verified Identity Platform token is the source of the user subject. During the bounded
legacy API-Key window, the proxy emits a scoped `LEGACY_NO_USER` context. A closed list of
API Gateway consumers/keys is configured with `REFERENCE_ONLY` or `INCOME_ONLY` scope;
arbitrary API Keys are never accepted. Reference legacy consumers receive only global
reference data. Income receives only the dedicated legacy income consumer. Internal service
calls use service identity/IAM, not a shared user API key.

The legacy consumer scope and income policy are separate configuration axes.

Legacy consumer scopes:

- `REFERENCE_ONLY`: legacy context may reach only global reference endpoints;
- `INCOME_ONLY`: legacy context may reach only the pre-constraint income client.

Income policies:

- `INCOME_BLOCKED`: reject all income traffic during a rollback decision;
- `LEGACY_ONLY`: allow the `INCOME_ONLY` consumer; reject JWT income contexts;
- `USER_ONLY`: allow authorized user context; reject `LEGACY_NO_USER`.

A `REFERENCE_ONLY` consumer is rejected by income under every policy, and an `INCOME_ONLY`
consumer is rejected by reference.

Before the `NOT NULL`/FK constraint phase, rollback first switches the proxy to
`INCOME_BLOCKED`, eliminating the race between the data check and policy change. The income
client switches to `AUTH_MODE=API_KEY` and keeps the `INCOME_ONLY` key active. It then
verifies that every `INC_` row belongs to the legacy owner. If the check passes, deploy the
legacy income revision and switch to `LEGACY_ONLY`. The constraint phase occurs only after
the ownership-aware revision is deployed, a cutover delta backfill has removed all null
ownership, and the observation window has completed. After the constraint is enforced,
legacy income is not a valid rollback target because it cannot write `USER_ID`; switch to
`INCOME_BLOCKED` and perform a forward-fix with `USER_ONLY`. On re-cutover, restore
`AUTH_MODE=JWT`. The policy and income revision are separate, ordered deployment units.

This boundary is based on the documented capabilities of [API Gateway JWT and backend
extensions](https://cloud.google.com/api-gateway/docs/oasv2-extensions), [API Gateway
service-account authentication](https://cloud.google.com/api-gateway/docs/authenticate-service-account),
and [Cloud Run service-to-service authentication](https://cloud.google.com/run/docs/authenticating/service-to-service).
Those documents do not provide a native custom authorization callout or configurable cache
for authorization decisions, so that responsibility belongs to `pf-svc-gateway-proxy`.

`pf-svc-income` must require a user context for every business endpoint and persist a non-null
foreign key to the owning user for every `INC_` entity. A workspace ID must not be accepted
as a substitute for the user ID in this phase. Workspace membership may be used later for
sharing, but it is not an income authorization grant today. The physical FK intentionally
couples `INC_` and `USR_` to the shared Neon database; moving to database-per-service later
would require an explicit contract/migration redesign.

`pf-svc-reference` must not receive a user or workspace filter merely because other services
become multi-user. Its data contract remains global, and every business endpoint requires a
valid Identity Platform authentication context. The proxy liveness endpoint may be public;
backend health is handled by native Cloud Run probes and is not publicly invokable or
exposed as a user endpoint. Authentication proves who is calling; it does not create a
`USER_ID` or `WORKSPACE_ID` relationship in `REF_` tables.

## Migration risks

Existing income data has one implicit owner. A migration must first identify that owner and
create/link the corresponding user. If ownership cannot be established, the migration must
stop and report the ambiguous rows; it must not assign them silently. The legacy owner
must complete a Google Sign-In login before backfill so Identity Platform creates or
exposes the canonical `uid`; PF must not invent a UID or create an arbitrary provider
identity on behalf of that person. During rollout, backwards-compatible deployment
ordering and a rollback plan are required because adding a non-null relationship is not
safely reversible after new users write data.

## Approved GCP identity and access decision

Google Cloud Identity Platform is approved as the managed authentication provider. PF
services will validate the Identity Platform JWT context, derive the stable `uid`, and
map it to `USR_USER`. API Keys are not an end-user identity mechanism and must not be used
to select or authorize a PF user's records. During migration, any retained API Key support
is compatibility-only, explicitly bounded, and scheduled for removal.

All business endpoints require authentication by default, including `pf-svc-reference`.
Reference data remains global and has no user/workspace foreign key. Proxy liveness is
public; backend health is reachable only by native Cloud Run probes and is not publicly
invokable or exposed as a user endpoint.

## GCP identity-service options and cost baseline

Use **Google Cloud Identity Platform** as the managed authentication provider and keep
`pf-svc-user` as the application-domain service. Identity Platform can issue/verify the
user identity represented by a stable provider subject (`uid`); it does not own PF
profiles, workspaces, memberships, administrator invariants, or income authorization.
Those remain in the `USR_` schema and service contracts.

For the lowest-cost initial deployment, prefer Tier 1 providers covered by the published
Identity Platform no-cost allowance (currently documented as up to 50,000 monthly active
users). Avoid SMS, SAML, and OIDC federation unless required because their quotas/cost
model differs. Confirm the applicable project billing and provider tier before enabling
production traffic.

Identity Platform multi-tenancy must not be confused with PF workspaces: provider tenants
are authentication/configuration silos, while PF workspaces are business-domain sharing
units. Do not map one automatically to the other.

Official references:

- [Identity Platform product comparison](https://cloud.google.com/identity-platform/docs/product-comparison)
- [Identity Platform pricing](https://cloud.google.com/identity-platform/pricing)
- [Firebase pricing](https://firebase.google.com/pricing)
- [Firebase Authentication limits](https://firebase.google.com/docs/auth/limits)
- [Identity Platform multi-tenancy](https://cloud.google.com/identity-platform/docs/multi-tenancy)

## Approved policy decisions and remaining implementation facts

The following policy decisions are approved:

- The initial API exposes self-deactivation only. Workspace administrators manage memberships
  but do not deactivate identities; no system-administrator API role is introduced. Emergency
  operational disablement uses the Cloud Run Job with the map
  `workspace_id → successor_user_id`: the Job requires an active successor for each affected
  workspace, promotes each successor, and disables the target in one transaction when needed.
  Operators must not disable Identity Platform directly and bypass workspace invariants.
- Invitation creation accepts a normalized email, performs no user-search endpoint, and returns
  a generic response that does not disclose whether the email belongs to PF. The invitation
  can be accepted only after the email signs in with a verified matching JWT and resolves to
  an approved user through the normal JIT flow.
- `INC_*.USER_ID` uses a physical `pf-db` foreign key to `USR_USER` with `ON DELETE RESTRICT`;
  this is a schema contract, not a service-to-service table read.
- Google Sign-In through Identity Platform is the only initial login provider. Email/password,
  SMS, SAML, OIDC federation, and other providers are deferred.
- The Identity Platform `uid` is the stable login subject and the unique mapping key in
  `USR_USER`; provisioning is just-in-time only for identities with an active
  registration-allowlist entry; the legacy owner is the first entry. Unknown Google
  identities are rejected during rollout.
- Open registration remains disabled through the final rollout validation gate. The
  allowlist contains only the legacy owner until constraints are applied, API Keys are retired,
  and the final validation gate passes; adding other identities or opening registration
  requires an explicit later decision.
  Approval lives in `USR_REGISTRATION_ALLOWLIST`, keyed by normalized email; Google JWT
  `email_verified=true` is mandatory. Workspace invitations do not grant registration approval.
- API Gateway and service-side token validation are required. `pf-svc-gateway-proxy`
  introspects user status through private `pf-svc-user` with a maximum 60-second cache;
  services receive trusted status context and do not query `USR_` directly. Services must
  not authorize from an untrusted caller-supplied user ID header.
- Users are logically deactivated rather than physically deleted by default. Income
  ownership is not transferred automatically. The upsert/introspection operation never
  changes an existing user's lifecycle state, so it cannot reactivate a disabled user.
- A workspace creator becomes its first member and administrator atomically.
- Only administrators manage membership and administrator roles. The last member and last
  administrator cannot be removed or demoted.
- All membership additions after workspace creation use administrator invitation followed by
  invitee acceptance; pending invitations do not count as members or administrators.
- Disabled users do not count as active members or administrators. If deactivation would
  leave a user as the sole member of a workspace, explicit archival may occur in the same
  transaction. If other members remain, the user must transfer administration to another
  active member; deactivation must not archive a workspace that still has active members.
- Directly associated user ownership is the only current financial authorization model;
  workspace sharing remains deferred.

The following are implementation facts to verify, not new architecture choices:

- the exact legacy user identity and evidence needed for the income backfill;
- the final inventory of public health/operational endpoints, using public proxy liveness and
  native private backend probes;
- the concrete API schemas and compatibility dates for API Key removal;
- the future financial tables that may eventually support workspace sharing;
- the final `pf-svc-gateway-proxy` trusted-context contract and Cloud Run IAM allowlist;
- the exact configured legacy API Gateway consumer/key reference, without storing its value;
- the final income policy configuration rollout and rollback evidence;
- reactivation is explicitly out of scope for the initial release; a disabled user requires
  a separately authorized future reactivation workflow;
- self-deactivation requires explicit confirmation and `auth_time` no older than 5 minutes.

These are implementation facts and delivery details, not open choices to replace the
approved architecture.

## Postman impact

The independent `pf-postman` repository must be part of the delivery, not an afterthought.
After the owning services publish their API contracts, update the collection with the
approved `pf-svc-user` requests for profile lookup/self-deactivation, workspace creation,
invitation/acceptance, membership exit, and administrator operations. User creation is
exercised only through the first-login JIT flow, not a direct create-user request. Add sanitized variables and only the environments
needed by the approved contract; never commit API keys, tokens, passwords, or personal data.

The collection must also cover the `pf-svc-income` user-context contract, including a
same-user happy path and a cross-user denial path in the appropriate non-smoke/integration
validation tier. Reference requests must continue to work without user/workspace context.
Ordering, OpenAPI coverage, environment placeholders, and read-only smoke restrictions
must follow `postman/AGENTS.md`. Postman changes depend on finalized service API docs and
must be validated before release.
