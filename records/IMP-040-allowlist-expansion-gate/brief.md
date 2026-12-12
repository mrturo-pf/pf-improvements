# Brief: allowlist expansion gate

Date: 2026-12-11

Status: proposed; authorization pending

Level: M

Type: process

Scope: Define and record the validation gate that must pass before any identity is added to the production registration allowlist or registration is opened. IMP-021 keeps registration closed; its prerequisites are tracked as separate improvements.

## Objective

Define and record the validation gate that must pass before any identity is added to the production registration allowlist or registration is opened. IMP-021 keeps registration closed; its prerequisites are tracked as separate improvements.

## Non-objectives

- No allowlist change or opening of registration as part of defining the gate.
- No redesign of registration approval, which stays in `USR_REGISTRATION_ALLOWLIST`.

## Affected repositories

`pf-base`, `pf-svc-user`

## Current behavior

- IMP-021 keeps registration closed: the production allowlist holds a single active entry, the legacy owner (the test identity's entry was revoked on 2026-12-12), and the brief and recommendation say it must stay closed until a final validation gate passes. The gate itself is not defined as a checklist.
- Known prerequisites are tracked separately: IMP-034 (per-user uniqueness, which currently reveals whether a name or id exists in another user's data), IMP-036 (backend user-context trust model), IMP-039 (deferred multi-user validation), and IMP-041 (user service hardening, in particular binding invitation acceptance to the verified identity).

Discovered in: `records/IMP-021-multi-user-workspaces/brief.md (registration stays closed until the final validation gate)`.

## Constraints

- The gate must be checkable and evidence-based, not a statement of intent.
- The approver is the owner; agents never approve an allowlist change.

## Acceptance criteria

1. A recorded gate checklist lists the prerequisites, the evidence required for each, and who approves.
2. Adding an allowlist entry or opening registration requires the gate to be completed and referenced.
3. The prerequisites IMP-034, IMP-036, IMP-039, and IMP-041 are completed or explicitly accepted with their risk.
