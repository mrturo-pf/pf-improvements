# IMP-021 authorization-contract gate evidence

Date: 2026-12-08
Scope: Identity Platform billing/configuration and audit-event definition.

## Identity Platform billing/configuration

Read-only GCP verification for project `coreassistant-474022` reported:

```text
billingEnabled=true
billingAccount=<redacted>
identitytoolkit.googleapis.com=enabled
```

This confirms that the project has billing enabled and the Identity Toolkit API enabled.
The official Identity Platform pricing table documents Tier 1 providers with a zero price from
0 through 50,000 MAU: https://cloud.google.com/identity-platform/pricing. Current MAU/billing
consumption is not exposed by the approved local `gcloud` surface; billing remains enabled and
registration expansion still requires an explicit product/operations approval.

## Audit-event catalog

The following catalog is the approved minimum for IMP-021. Events are structured logs or durable
outbox/audit records owned by the component named below. They use the request ID when one exists
and a generated operation ID otherwise.

| Event | Owner | Required fields | Forbidden fields |
|---|---|---|---|
| `user.identity_context_resolved` | gateway proxy | request ID, principal type, service, outcome, latency | token, Authorization header, email, raw claims |
| `user.identity_rejected` | gateway proxy | request ID, reason code, service, outcome | token, Authorization header, raw claims |
| `user.jit_provisioned` | pf-svc-user | request ID, user ID, outcome, provisioned flag | token, UID, email, request body |
| `user.registration_rejected` | pf-svc-user | request ID, stable reason code, outcome | email, UID, token, allowlist contents |
| `workspace.membership_changed` | pf-svc-user | request ID, workspace ID, actor user ID, target user ID, action, outcome | email, token, invitation token, financial data |
| `workspace.invitation_changed` | pf-svc-user | request ID, workspace ID, invitation ID, action, outcome, expiry class | invitation token, email, token digest, raw payload |
| `user.deactivation_requested` | pf-svc-user | request ID, user ID, auth recency result, outcome | token, email, UID, confirmation payload |
| `identity_action_outbox_processed` | outbox Job | operation ID, outbox ID, action type, attempt, outcome, latency | identity UID, token, database URL, provider response |
| `identity_action_outbox_failed` | outbox Job | operation ID, outbox ID, action type, attempt, bounded error class, retry state | token, UID, connection string, raw provider response |
| `income.authorization_denied` | income service | request ID, user-context presence class, outcome, reason code | user email, token, payroll payload, amounts |

Implementation note (2026-12-11): `pf-svc-income` emits the structured event `user_context_rejected`
with only a reason code (`user_id_invalid`, `user_status_invalid`, or `user_not_active`) in place of
`income.authorization_denied`; it carries no header values.

### Retention and handling

- Request IDs and operation IDs are correlation handles, not authentication material.
- User IDs and workspace IDs are allowed only where required for internal authorization/audit;
  they must not be combined with email or token claims in the same event.
- Tokens, Authorization headers, Identity Platform UIDs, emails, invitation tokens, database URLs,
  payroll values, salaries, and raw provider responses never enter logs or improvement artifacts.
- Error values are reduced to stable classes/codes and bounded lengths.
- Audit access follows least privilege; sanitized evidence is the only material copied into the
  public improvements repository.

## Gate result

- Audit-event catalog: defined.
- Billing enabled/API enabled: verified.
- Tier-1 0–50,000 MAU pricing allowance: confirmed from the official pricing source.
- Current MAU consumption: not exposed by the approved local `gcloud` surface; no consumption
  estimate is inferred or stored as evidence.
