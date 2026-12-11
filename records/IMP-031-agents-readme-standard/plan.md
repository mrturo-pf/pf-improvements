# Plan: AGENTS.md and README.md standard

Date: 2026-12-10

Status: implementation pending; authorization required

Level: L

## Coordination gates

- [x] Open the coordination Issue with the `Ecosystem improvement` template and add it
      to the `PF Ecosystem Improvements` Project ([pf-base#54](https://github.com/mrturo-pf/pf-base/issues/54)).
- [x] Decide the open questions in [`investigation.md`](investigation.md): shared-rule
      linking style, drift-check ownership, and the local proxy-helper replacement
      (see Decisions).
- [x] Approve the standard in [`recommendation.md`](recommendation.md) (see Decisions).

## Decisions

- 2026-12-10 — Shared rules: local files keep a one-line summary plus a link to the
  root `AGENTS.md` section.
- 2026-12-10 — Drift detection: implement the check as a script in `pf-svc-common`
  run by each repository's CI, and reuse the same script as a policy under `IMP-028`.
- 2026-12-10 — Local proxy helper: replace maintainer-local paths and aliases with a
  generic, self-contained instruction that unsets the HTTP(S) proxy environment
  variables inline.
- 2026-12-10 — The standard in `recommendation.md` is approved by the owner.

## Phase 1 — Correct contradictions

- [x] `pf-base`: merge pull request #53 (contribution workflow) ([pf-base#53](https://github.com/mrturo-pf/pf-base/pull/53)).
- [x] `pf-base` ([pf-base#56](https://github.com/mrturo-pf/pf-base/pull/56)): reconcile the direct-call statement between root `README.md` and
      `AGENTS.md`; add `pf-svc-user` to the documentation contracts and separate
      file entries from contract descriptions.
- [x] `pf-postman`: replace the direct-to-`main` workflow with the pull-request workflow
      ([pf-postman#24](https://github.com/mrturo-pf/pf-postman/pull/24)).
- [x] `pf-svc-gateway-proxy` ([pf-svc-gateway-proxy#34](https://github.com/mrturo-pf/pf-svc-gateway-proxy/pull/34)): update routes, user-context propagation, and ownership
      after verifying the current route definitions.
- [x] `pf-svc-reference`, `pf-svc-income`: restore the lost CI/CD heading and move
      content out of "CLI policy" ([pf-svc-reference#31](https://github.com/mrturo-pf/pf-svc-reference/pull/31),
      [pf-svc-income#57](https://github.com/mrturo-pf/pf-svc-income/pull/57)).
- [x] `pf-svc-user`: create `docs/api.md` from the verified OpenAPI
      ([pf-svc-user#20](https://github.com/mrturo-pf/pf-svc-user/pull/20)); code gaps found while documenting
      are tracked as `IMP-032` ([pf-base#57](https://github.com/mrturo-pf/pf-base/issues/57)).
- [x] `pf-improvements` ([pf-improvements#55](https://github.com/mrturo-pf/pf-improvements/pull/55)): align `workflow.md` repository list, Postman ownership, and
      artifact paths with `README.md` and `AGENTS.md`.

## Phase 2 — Remove environment coupling

- [x] Replace maintainer-local helper paths and aliases with neutral wording in every
      `AGENTS.md` ([pf-base#58](https://github.com/mrturo-pf/pf-base/pull/58), [pf-db#47](https://github.com/mrturo-pf/pf-db/pull/47),
      [pf-sheets#18](https://github.com/mrturo-pf/pf-sheets/pull/18), [pf-svc-common#68](https://github.com/mrturo-pf/pf-svc-common/pull/68),
      [pf-svc-reference#32](https://github.com/mrturo-pf/pf-svc-reference/pull/32),
      [pf-svc-income#58](https://github.com/mrturo-pf/pf-svc-income/pull/58),
      [pf-improvements#56](https://github.com/mrturo-pf/pf-improvements/pull/56)).
- [x] Move employer-internal package mirror configuration out of versioned `.npmrc`
      files, after confirming CI does not depend on it ([pf-sheets#18](https://github.com/mrturo-pf/pf-sheets/pull/18),
      [pf-postman#25](https://github.com/mrturo-pf/pf-postman/pull/25)).
- [x] Search all repositories for remaining home-directory paths, aliases, and
      internal hosts; record the sanitized result here. Result: none remain in active
      files; historical `HIST-007` paths sanitized with authorization
      ([pf-improvements#58](https://github.com/mrturo-pf/pf-improvements/pull/58)). Real employer data moved to
      `IMP-033` ([pf-base#59](https://github.com/mrturo-pf/pf-base/issues/59)) and the GCP project id to `IMP-034`
      ([pf-base#60](https://github.com/mrturo-pf/pf-base/issues/60)).

## Phase 3 — Single source for shared rules

- [x] Ensure each shared rule is complete in the root `AGENTS.md` ([pf-base#61](https://github.com/mrturo-pf/pf-base/pull/61)).
- [x] Replace local copies with a one-sentence summary and link in each repository
      ([pf-db#48](https://github.com/mrturo-pf/pf-db/pull/48), [pf-sheets#19](https://github.com/mrturo-pf/pf-sheets/pull/19), [pf-svc-common#69](https://github.com/mrturo-pf/pf-svc-common/pull/69),
      [pf-svc-reference#33](https://github.com/mrturo-pf/pf-svc-reference/pull/33), [pf-svc-income#59](https://github.com/mrturo-pf/pf-svc-income/pull/59), [pf-postman#26](https://github.com/mrturo-pf/pf-postman/pull/26)).
- [x] Reduce the root `README.md` to summaries that link to the root `AGENTS.md`
      ([pf-base#61](https://github.com/mrturo-pf/pf-base/pull/61)).

## Phase 4 — Apply the structure

- [x] Restructure each local `AGENTS.md` to the standard sections ([pf-db#49](https://github.com/mrturo-pf/pf-db/pull/49),
      [pf-sheets#20](https://github.com/mrturo-pf/pf-sheets/pull/20), [pf-svc-common#70](https://github.com/mrturo-pf/pf-svc-common/pull/70), [pf-svc-gateway-proxy#35](https://github.com/mrturo-pf/pf-svc-gateway-proxy/pull/35),
      [pf-svc-income#60](https://github.com/mrturo-pf/pf-svc-income/pull/60), [pf-svc-reference#34](https://github.com/mrturo-pf/pf-svc-reference/pull/34), [pf-svc-user#21](https://github.com/mrturo-pf/pf-svc-user/pull/21),
      [pf-postman#27](https://github.com/mrturo-pf/pf-postman/pull/27), [pf-improvements#60](https://github.com/mrturo-pf/pf-improvements/pull/60)).
- [x] Expand `pf-svc-user` and `pf-svc-gateway-proxy` guides to cover all applicable
      sections ([pf-svc-user#21](https://github.com/mrturo-pf/pf-svc-user/pull/21), [pf-svc-gateway-proxy#35](https://github.com/mrturo-pf/pf-svc-gateway-proxy/pull/35)).
- [x] Move procedural content from `pf-postman/README.md` and large `AGENTS.md`
      sections into `docs/` ([pf-postman#27](https://github.com/mrturo-pf/pf-postman/pull/27), [pf-svc-common#70](https://github.com/mrturo-pf/pf-svc-common/pull/70)).
- [x] Normalize local `README.md` files, including `pf-svc-common` and
      `pf-svc-gateway-proxy` ([pf-svc-common#70](https://github.com/mrturo-pf/pf-svc-common/pull/70), [pf-svc-gateway-proxy#35](https://github.com/mrturo-pf/pf-svc-gateway-proxy/pull/35),
      [pf-svc-user#21](https://github.com/mrturo-pf/pf-svc-user/pull/21)).

## Phase 5 — Drift detection

- [x] Implement the advisory link and local-reference check in the approved home
      (`pf-svc-common/scripts/check_docs.py` and a reusable workflow: [pf-svc-common#71](https://github.com/mrturo-pf/pf-svc-common/pull/71),
      [pf-svc-common#72](https://github.com/mrturo-pf/pf-svc-common/pull/72)).
- [x] Run it across all repositories and fix findings (first run: 5 broken links or
      anchors and 1 false positive; fixed in [pf-db#49](https://github.com/mrturo-pf/pf-db/pull/49), [pf-svc-reference#34](https://github.com/mrturo-pf/pf-svc-reference/pull/34),
      [pf-base#62](https://github.com/mrturo-pf/pf-base/pull/62), and the checker). Caller workflows added in every repository
      (advisory).
- [x] Promote it to a required check after one clean cycle. Clean cycle confirmed on
      2026-12-10: manual runs on `main` report 0 findings in all ten repositories.
      Strict mode: [pf-svc-common#74](https://github.com/mrturo-pf/pf-svc-common/pull/74). `Documentation links` added to the required
      checks of `main` in all ten repositories on 2026-12-11 with owner authorization;
      every other protection setting unchanged.

## Validation

- [x] Each repository's language, banned-term, and Markdown checks pass (every phase
      pull request merged with green required checks; documentation check 0 findings).
- [x] Every acceptance criterion in [`brief.md`](brief.md) has a linked pull request:

      | Criterion | Evidence |
      | --- | --- |
      | 1. Written standard | [`recommendation.md`](recommendation.md), [pf-improvements#53](https://github.com/mrturo-pf/pf-improvements/pull/53); approved (Decisions) |
      | 2. No contradictions | Phase 1 pull requests; final search below |
      | 3. Single source per rule | Phase 3 pull requests ([pf-base#61](https://github.com/mrturo-pf/pf-base/pull/61) and local links) |
      | 4. Standard service sections | Phase 4 pull requests |
      | 5. API docs listed | [pf-svc-user#20](https://github.com/mrturo-pf/pf-svc-user/pull/20), [pf-base#56](https://github.com/mrturo-pf/pf-base/pull/56) |
      | 6. No local or internal references | Phase 2 pull requests, [pf-improvements#58](https://github.com/mrturo-pf/pf-improvements/pull/58), documentation check |
      | 7. Automated check | [pf-svc-common#71](https://github.com/mrturo-pf/pf-svc-common/pull/71), [pf-svc-common#72](https://github.com/mrturo-pf/pf-svc-common/pull/72), [pf-svc-common#73](https://github.com/mrturo-pf/pf-svc-common/pull/73), caller workflows |
- [x] A final cross-repository search confirms no remaining contradictions from the
      investigation.

## Delivery order

Phases 1 and 2 first, one pull request per repository. Phase 3 lands in `pf-base`
before local link-only replacements. Phase 4 follows per repository. Phase 5 can start
after Phase 1.

## Rollback

Each change is an isolated documentation pull request and can be reverted
independently. Reverting a local link-only change requires restoring the previous
local text only if the root section was also reverted.

## Change log

- 2026-12-10 — Phase 1 merged in all seven repositories.
- 2026-12-10 — Phase 2 started. Findings outside this improvement's scope: functional
  payroll template identifiers that name a real employer (database seed, tests, and
  Postman fixture), absolute paths in historical records, and a real GCP project id
  in deployment configuration and scripts. These require a separate owner decision;
  historical evidence is not rewritten without explicit authorization.
- 2026-12-10 — Phase 2 merged. `pf-postman` `validate.yml` path filter removed so the
  required `Postman assets validation` check runs on every pull request
  ([pf-postman#25](https://github.com/mrturo-pf/pf-postman/pull/25)).
- 2026-12-10 — Phase 3 started: shared rules completed in the root `AGENTS.md`
  (request correlation, gateway URL publication, post-push monitoring, network
  resilience) and local copies replaced by summaries with links. Lost "Language
  policy" headings restored in `pf-db` and `pf-svc-income`.
- 2026-12-10 — Phase 3 merged in eight repositories.
- 2026-12-10 — Phase 4 started. Additional findings fixed in scope: lost headings in
  `pf-db` (development commands under "CLI policy") and `pf-sheets` (API and Postman
  rule under "CLI policy"); stale `pf-base/postman/...` paths and nonexistent Postman
  variables in service guides; `pf-postman` documentation describing three workflows
  removed earlier as stale; relative links to the root `AGENTS.md` that break on GitHub.
- 2026-12-10 — Phase 4 merged in nine repositories. The new check also found two lost
  endpoint headings in `pf-svc-reference/docs/api.md`.
- 2026-12-10 — Phase 5: `check_docs.py` merged in `pf-svc-common`; caller workflows
  opened in every repository in advisory mode. Promotion to `strict` and a required
  check needs a clean cycle and explicit owner authorization for branch protection.
- 2026-12-10 — First CI cycle was not clean: the checker resolved links against the
  local workspace, so links to sibling repositories under `modules/`, the ignored
  `modules/INDEX.json`, and paths outside a repository passed locally but are broken
  on GitHub (44 links in `pf-base`, `pf-sheets`, and `pf-svc-reference`). The checker
  now requires tracked targets inside the repository, and its tests no longer emit CI
  annotations. The clean cycle restarts after these fixes merge.
- 2026-12-10 — Clean cycle confirmed (0 findings on `main` in all ten repositories).
  Final search found no direct-to-`main` rule, root Postman ownership, workspace
  Postman path, or local proxy helper in active guidance; `IMP-006` historical evidence
  keeps its original Postman location. Strict mode opened; required-check promotion
  awaits owner authorization.
- 2026-12-11 — `Documentation links` is a required check in all ten repositories.
  All phases and validation items are complete; the improvement is ready to close.
