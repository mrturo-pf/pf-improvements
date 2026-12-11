# Investigation: AGENTS.md and README.md standard

Date: 2026-12-10

Status: findings recorded; design pending

Level: L

Type: documentation / developer-experience / privacy

## Scope

All `AGENTS.md` and `README.md` files at the root of every PF repository checkout:
`pf-base`, `pf-db`, `pf-svc-reference`, `pf-svc-income`, `pf-svc-user`,
`pf-svc-gateway-proxy`, `pf-svc-common`, `pf-sheets`, `pf-postman`, and
`pf-improvements`. Nested helper READMEs (`scripts/*`, `secrets/`, `architecture/`)
were inventoried but not evaluated in depth. `pf-improvements/workflow.md` was
included because it states ecosystem-wide lifecycle rules.

## Trigger

A commit of new agent definitions to `pf-base` and `pf-improvements` failed on
push: both protected `main` branches require status checks and reject direct
pushes, while the root `AGENTS.md`, root `README.md`, and `pf-postman/AGENTS.md`
documented a direct-to-`main` workflow. Branch protection was verified through the
GitHub API for `pf-base`, `pf-improvements`, `pf-postman`, `pf-svc-user`, and
`pf-svc-gateway-proxy`: all require status checks and block force-push and deletion.
The root correction is proposed separately in `pf-base` pull request #53; the
broader inconsistency motivated this investigation.

## Inventory

| File | Lines | Observation |
| --- | --- | --- |
| `pf-base/AGENTS.md` | 273 | Strong boundary definition between root and local guidance |
| `pf-base/README.md` | 169 | Repeats root `AGENTS.md` sections |
| `pf-db/AGENTS.md` | 247 | Complete; procedural sections could move to `docs/` |
| `pf-svc-reference/AGENTS.md` | 200 | Near-duplicate of `pf-svc-income` |
| `pf-svc-income/AGENTS.md` | 205 | Near-duplicate of `pf-svc-reference` (57 differing lines) |
| `pf-sheets/AGENTS.md` | 206 | Complete |
| `pf-svc-common/AGENTS.md` | 136 | Complete; README has no contribution section |
| `pf-svc-gateway-proxy/AGENTS.md` | 37 | Stale and under-specified |
| `pf-svc-user/AGENTS.md` | 24 | Under-specified |
| `pf-postman/AGENTS.md` | 96 | Stale contribution workflow |
| `pf-postman/README.md` | 451 | Operational runbooks embedded in the README |
| `pf-improvements/AGENTS.md` | 57 | Adequate |

## Findings

### Facts: contradictory or stale guidance

1. `pf-postman/AGENTS.md` ("Contribution workflow") instructs committing directly to
   `main`; the branch is protected with required checks.
2. `pf-svc-gateway-proxy/AGENTS.md` ("Contract") lists only `/reference/{path}` and
   `/income/{path}` and states business logic lives in reference and income, while the
   root `README.md` describes routing to `pf-svc-user` and user-context propagation.
3. The root `README.md` ("How they relate") states services never call each other
   through direct Cloud Run URLs; the root `AGENTS.md` ("Shared rules") documents a
   transitional direct income-to-reference call.
4. The root `AGENTS.md` classifies `pf-svc-user` endpoints as an HTTP contract, but
   its "Documentation contracts" list omits it and `pf-svc-user/docs/api.md` does not
   exist. The same list mixes file paths with a contract description.
5. In `pf-svc-reference/AGENTS.md` and `pf-svc-income/AGENTS.md`, the "CLI policy"
   section contains unrelated GitHub-proxy and deployment content, consistent with a
   lost "CI/CD" heading.
6. `pf-improvements/workflow.md` lists the affected repositories without
   `pf-svc-user`, `pf-svc-gateway-proxy`, or `pf-postman`; refers to a "root Postman
   collection" although Postman assets live in the independent `pf-postman`
   repository; and places investigations under `modules/*/docs/investigations/`,
   whereas `README.md` and `AGENTS.md` of the same repository use
   `records/<ID>-<slug>/investigation.md`.

### Facts: duplication

7. The GitHub proxy-reset block appears in the root and in four local `AGENTS.md`
   files; post-push monitoring and network-resilience rules appear in at least three.
8. Financial precision, `X-Request-ID`, gateway entry point, database runtime
   identity, and TDD sections are restated in each service with minor variations.
9. The root `README.md` restates "Contribution workflow" and "Global conventions"
   from the root `AGENTS.md`; the duplicated direct-to-`main` rule drifted in both.

### Facts: privacy and environment coupling (public repositories)

10. Five `AGENTS.md` files reference a maintainer-local proxy-reset script path under
    the home directory and a personal shell alias.
11. `.npmrc` files in `pf-sheets` and `pf-postman` point to an employer-internal
    package mirror, and an evidence runbook referenced a corporate network by an
    employer-specific name (sanitized in `pf-improvements` pull request #52).

### Inferences

- Rules copied into several files drift because each copy is updated independently;
  findings 1, 3, and 9 are instances of that failure mode.
- Agents reading a local `AGENTS.md` cannot tell which rules are ecosystem-wide and
  which are local, so stale local copies may override a corrected root rule.
- No automated check detects documentation drift, broken links, or local-environment
  references; current checks cover language and banned terms only.

### Unknowns requiring a decision

- Whether shared service rules should be linked from the root `AGENTS.md` or kept as
  short local summaries with a link.
- Whether drift checks belong in this improvement or in `IMP-027` policy as code.
- The target replacement for maintainer-local network helpers (generic wording, a
  versioned helper in `pf-svc-common`, or ignored local configuration).

## Conclusion

Proceed. The defects are real, cross-repository, and already caused a failed
delivery. Level L applies because the change touches every repository's agent
guidance and a privacy-sensitive cleanup.
