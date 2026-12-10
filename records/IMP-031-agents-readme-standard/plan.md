# Plan: AGENTS.md and README.md standard

Date: 2026-12-10

Status: implementation pending; authorization required

Level: L

## Coordination gates

- [ ] Open the coordination Issue with the `Ecosystem improvement` template and add it
      to the `PF Ecosystem Improvements` Project.
- [ ] Decide the open questions in [`investigation.md`](investigation.md): shared-rule
      linking style, drift-check ownership, and the local proxy-helper replacement.
- [ ] Approve the standard in [`recommendation.md`](recommendation.md).

## Phase 1 — Correct contradictions

- [ ] `pf-base`: merge pull request #53 (contribution workflow).
- [ ] `pf-base`: reconcile the direct-call statement between root `README.md` and
      `AGENTS.md`; add `pf-svc-user` to the documentation contracts and separate
      file entries from contract descriptions.
- [ ] `pf-postman`: replace the direct-to-`main` workflow with the pull-request workflow.
- [ ] `pf-svc-gateway-proxy`: update routes, user-context propagation, and ownership
      after verifying the current route definitions.
- [ ] `pf-svc-reference`, `pf-svc-income`: restore the lost CI/CD heading and move
      content out of "CLI policy".
- [ ] `pf-svc-user`: create `docs/api.md` from the verified OpenAPI.
- [ ] `pf-improvements`: align `workflow.md` repository list, Postman ownership, and
      artifact paths with `README.md` and `AGENTS.md`.

## Phase 2 — Remove environment coupling

- [ ] Replace maintainer-local helper paths and aliases with neutral wording in every
      `AGENTS.md`.
- [ ] Move employer-internal package mirror configuration out of versioned `.npmrc`
      files, after confirming CI does not depend on it.
- [ ] Search all repositories for remaining home-directory paths, aliases, and
      internal hosts; record the sanitized result here.

## Phase 3 — Single source for shared rules

- [ ] Ensure each shared rule is complete in the root `AGENTS.md`.
- [ ] Replace local copies with a one-sentence summary and link in each repository.
- [ ] Reduce the root `README.md` to summaries that link to the root `AGENTS.md`.

## Phase 4 — Apply the structure

- [ ] Restructure each local `AGENTS.md` to the standard sections.
- [ ] Expand `pf-svc-user` and `pf-svc-gateway-proxy` guides to cover all applicable
      sections.
- [ ] Move procedural content from `pf-postman/README.md` and large `AGENTS.md`
      sections into `docs/`.
- [ ] Normalize local `README.md` files, including `pf-svc-common` and
      `pf-svc-gateway-proxy`.

## Phase 5 — Drift detection

- [ ] Implement the advisory link and local-reference check in the approved home.
- [ ] Run it across all repositories and fix findings.
- [ ] Promote it to a required check after one clean cycle.

## Validation

- [ ] Each repository's language, banned-term, and Markdown checks pass.
- [ ] Every acceptance criterion in [`brief.md`](brief.md) has a linked pull request.
- [ ] A final cross-repository search confirms no remaining contradictions from the
      investigation.

## Delivery order

Phases 1 and 2 first, one pull request per repository. Phase 3 lands in `pf-base`
before local link-only replacements. Phase 4 follows per repository. Phase 5 can start
after Phase 1.

## Rollback

Each change is an isolated documentation pull request and can be reverted
independently. Reverting a local link-only change requires restoring the previous
local text only if the root section was also reverted.
