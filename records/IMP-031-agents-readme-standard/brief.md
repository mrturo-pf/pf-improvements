# Brief: AGENTS.md and README.md standard

Date: 2026-12-10

Status: proposed; authorization pending

Level: L

Type: documentation / developer-experience / privacy

Scope: define and apply one structure and content standard for `AGENTS.md` and
`README.md` across the PF ecosystem, remove contradictions and duplicated rules, and
remove maintainer-local or employer-specific references from public repositories.

## Objective

Every PF repository has a `README.md` for people and an `AGENTS.md` for agents, with
predictable structure, a single source for each rule, and content that matches the
current implementation, branch protection, and ownership boundaries.

## Non-objectives

- No change to code, APIs, schemas, deployments, or branch-protection settings.
- No rewrite of `docs/*.md` beyond receiving content moved out of `AGENTS.md` or
  `README.md`.
- No change to the ownership model defined in the root `AGENTS.md`.

## Affected repositories

`pf-base` (owner), `pf-db`, `pf-svc-reference`, `pf-svc-income`, `pf-svc-user`,
`pf-svc-gateway-proxy`, `pf-svc-common`, `pf-sheets`, `pf-postman`, and
`pf-improvements`.

## Current behavior

See [`investigation.md`](investigation.md): six contradictory or stale statements,
rules duplicated across four to six files, two under-specified service guides, an
oversized `pf-postman/README.md`, and maintainer-local or employer-specific
references in public repositories.

## Constraints

- The root `AGENTS.md` remains the owner of ecosystem rules; local files own
  implementation guidance (existing "Purpose and document boundaries" section).
- Each repository changes through its own pull request and required checks.
- Language and banned-term checks must keep passing.
- Content remains sanitized; no credentials, personal data, or employer-internal
  identifiers.

## Acceptance criteria

1. A written standard defines the purpose, required sections, and size guidance for
   `README.md` and `AGENTS.md`, at the root and in local repositories.
2. No `AGENTS.md`, `README.md`, or `workflow.md` contradicts verified branch
   protection, routing, or ownership (all investigation facts 1–6 resolved).
3. Each ecosystem rule is stated in full in exactly one place; local files link to it.
4. Every service `AGENTS.md` covers scope, architecture, invariants, contracts,
   development, validation, workflow, and references.
5. Every HTTP-contract owner, including `pf-svc-user`, has a `docs/api.md` listed in
   the root documentation contracts.
6. No versioned file references a maintainer home-directory path, personal shell
   alias, or employer-internal host.
7. An automated check (advisory first) detects broken relative links and
   local-environment references in Markdown.

## Testing expectations

Documentation-only changes do not require new tests. Each repository runs its
documented language, banned-term, and Markdown checks; the new link and
local-reference check runs in advisory mode before becoming required.

## Cost and operational questions

No cloud cost. CI cost is limited to a short Markdown check per pull request. Decide
whether the check lives in `pf-svc-common` or under `IMP-028`.
