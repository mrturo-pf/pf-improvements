# Plan: gateway config drift check

Date: 2026-12-12

Status: released on 2026-12-16 (`pf-svc-common` PR 82); both acceptance gates returned APPROVED WITH CONDITIONS; the owner decided to release in conversation on 2026-12-16

Level: M

## Slices

- [x] Read-only checks of the active configuration, done on 2026-12-16 and recorded in `investigation.md`: the full view returns the uploaded document and the backend service account field; the live document equals the checked-in map; naming format of the six retained configurations.
- [x] Recommendation written and approved on 2026-12-16 (product, then technical, then the owner); the owner decisions in the brief are answered (see `recommendation.md`).
- [x] `pf-tester` writes the comparator contract tests first in `tests/contract/` (identical documents exit 0; each field changed on one operation exits 1 naming path, method and field; a missing path or method on either side; `60` equals `60.0`; effective security and inheritance; bad, empty or zero-operation input exits 2; no address or service-account value in the output; the file rules pass on today's map and fail on a changed copy).
- [x] Implement the comparator script and the pull-request check (`actions/checkout@v7` like the existing workflows with `persist-credentials: false`, `contents: read`, no cloud access).
- [x] Write the procedure in `gateway/README.md` (also replacing its stale route list): apply, rollback, naming, retention, adding one route, per-route deadline.
- [x] [OP] Run the live comparison against the live configuration and against induced differences on a local copy; publish sanitized evidence (`evidence/live-compare-2026-12-16.md`); update the coordination Issue.
- [x] Update the roadmap rows and the Project together (on release); follow-ups to hand over: the stale `docs/operations.md` line on gateway authentication in the proxy repository, and the `X-API-Key` parameters (`IMP-037`).

## Change log

- 2026-12-16 technical acceptance (`pf-tech-lead`): APPROVED WITH CONDITIONS. Conditions: (1) the two induced cases the criterion 4 names (removed deadline, changed security) are added to the evidence: done, exit 1 each on local copies against the live configuration; (2) write-side flags and configuration quota and cost: the owner chose option A, a dated brief Amendment 2 moves them to the first apply (`IMP-056` step 7); (3) this plan updated: done.
- Follow-ups and owners: owner: weekly live check (calendar reminder outside the repository), decide the required check around 2026-12-30, check the expected service account once against IAM, verify the write-side flags at the first apply. `pf-svc-common` (new items): compare the other `x-google-backend` keys; pin actions by commit SHA; keep the 300 s constant in step with the proxy and Cloud Run timeout; guard `PROJECT`, `REGION` and `CFG` with `:?` in the README rollback and live-check blocks. `IMP-037` and the proxy repository: the `docs/operations.md` counts and the `X-API-Key` parameters. A CI read identity: deferred, a separate Level L item if wanted.
- 2026-12-16 product acceptance (`pf-product-owner`): ACCEPT WITH CONDITIONS. No blocking condition open. Conditions: (1) status line and last slice done on release: done; (2) `IMP-056` step 7 must add the verified `create`, `gateways update` and rollback flags and the observed quota and storage cost to this evidence and remove the "unverified" marks in `gateway/README.md`, and is not done without it; (3) the four `pf-svc-common` follow-ups need tracked entries (Issue or improvement), the owner decides the form; (4) the owner's independent service-account check against IAM is recorded, dated and sanitized, before the live check is relied on as a gate.
- 2026-12-16 release: the owner said "Cierra el item de IMP-043" and chose option A for the write-side flags; the item is `released`.

## Final summary

Shipped: `scripts/gateway_route_drift.py` (compare and rules modes), the `CI / Gateway route map` workflow (not a required check), 94 contract tests, and the apply, live check and rollback procedure in `gateway/README.md` (`pf-svc-common` PR 82). Live read-only comparison: exit 0 on the active configuration and exit 1 on five induced differences (`evidence/live-compare-2026-12-16.md`). Not shipped: verification of the write-side `gcloud` flags, quota and storage cost (first apply, `IMP-056` step 7), the independent service-account baseline (owner), the required-check decision (about 2026-12-30). Authoritative artifacts: `pf-svc-common` `gateway/README.md` and `scripts/gateway_route_drift.py`; this plan and `evidence/`. Workflow change needed: none found.
