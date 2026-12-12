# Brief: user service hardening

Date: 2026-12-12

Status: proposed; authorization pending

Level: M

Type: security

Scope: Close the invitation and identity-action gaps reported by the IMP-021 technical review in `pf-svc-user` before more users are invited: bind invitation acceptance to the verified identity, remove its race with archiving, revoke pending invitations on every archival path, make a repeated acceptance explicit, and make the identity-action outbox confirmable from its logs.

## Objective

Close the invitation and identity-action gaps reported by the IMP-021 technical review in `pf-svc-user` before more users are invited: bind invitation acceptance to the verified identity, remove its race with archiving, revoke pending invitations on every archival path, make a repeated acceptance explicit, and make the identity-action outbox confirmable from its logs.

## Non-objectives

- No change to registration, the allowlist, or the rule that user creation stays internal and just-in-time.
- No workspace sharing of income data.
- No new product-facing commands.

## Affected repositories

`pf-svc-user`

## Current behavior

- **Verified in the code:** invitation acceptance reads `email` and `email_verified` from the request body. The approved design (IMP-021 brief, item 7) requires acceptance to match the `email_verified` email of the verified JWT. The review reports that the effective binding is the email stored at first login.
- **Verified in logs:** the identity-action outbox completion event (`Identity outbox batch completed`) carries no counts, so a disable and revoke of an Identity Platform user cannot be confirmed from the logs alone.
- Reported by the retrospective technical review of IMP-021 (a read-only agent; code references are in `records/IMP-021-multi-user-workspaces/plan.md` section 12). Re-verify each point in the code as the first step of the plan. Acceptance does not lock the workspace row and can race with archiving.
- Reported by the retrospective technical review of IMP-021 (a read-only agent; code references are in `records/IMP-021-multi-user-workspaces/plan.md` section 12). Re-verify each point in the code as the first step of the plan. Leaving a workspace as its last member, and the emergency-disable archival path, archive a workspace without revoking its `PENDING` invitations; only the archive endpoint does (fixed in `pf-svc-user` PR #31).
- Reported by the retrospective technical review of IMP-021 (a read-only agent; code references are in `records/IMP-021-multi-user-workspaces/plan.md` section 12). Re-verify each point in the code as the first step of the plan. Accepting an invitation again after leaving the workspace is a silent no-op, because the membership insert does nothing on conflict with the existing membership key.

Discovered in: `records/IMP-021-multi-user-workspaces/plan.md section 12 (technical acceptance review)`.

## Constraints

- Behavior changes follow the `pf-svc-user` test policy: failing tests first, real PostgreSQL, 100% coverage.
- Responses must stay generic: no disclosure of registration status or of existing invitations.
- Any schema change belongs to `pf-db`.

## Acceptance criteria

1. Invitation acceptance is bound to the verified identity of the caller (its JWT email, not a client-supplied body field), with a test showing that a body claiming a different email or `email_verified: true` is rejected.
2. Acceptance and archiving are serialized per workspace, with a concurrency test.
3. Every archival path (archive, leave as last member, emergency disable) revokes the workspace's `PENDING` invitations, each covered by a test.
4. A repeated acceptance has an explicit, documented outcome instead of a silent no-op.
5. The outbox completion event reports counts (processed and failed) without identifiers, so disable and revoke can be confirmed from logs.
6. `docs/api.md`, the Postman request, and the contract tests are updated in the same change set.
