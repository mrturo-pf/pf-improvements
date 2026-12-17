# Plan: gateway config drift check

Date: 2026-12-12

Status: not started; provisional until the recommendation is approved

Level: M

## Slices

- [x] Read-only checks of the active configuration, done on 2026-12-16 and recorded in `investigation.md`: the full view returns the uploaded document and the backend service account field; the live document equals the checked-in map; naming format of the six retained configurations.
- [x] Recommendation written and approved on 2026-12-16 (product, then technical, then the owner); the owner decisions in the brief are answered (see `recommendation.md`).
- [x] `pf-tester` writes the comparator contract tests first in `tests/contract/` (identical documents exit 0; each field changed on one operation exits 1 naming path, method and field; a missing path or method on either side; `60` equals `60.0`; effective security and inheritance; bad, empty or zero-operation input exits 2; no address or service-account value in the output; the file rules pass on today's map and fail on a changed copy).
- [x] Implement the comparator script and the pull-request check (`actions/checkout@v7` like the existing workflows with `persist-credentials: false`, `contents: read`, no cloud access).
- [x] Write the procedure in `gateway/README.md` (also replacing its stale route list): apply, rollback, naming, retention, adding one route, per-route deadline.
- [x] [OP] Run the live comparison against the live configuration and against induced differences on a local copy; publish sanitized evidence (`evidence/live-compare-2026-12-16.md`); update the coordination Issue.
- [ ] Update the roadmap rows and the Project together; follow-ups to hand over: the stale `docs/operations.md` line on gateway authentication in the proxy repository, and the `X-API-Key` parameters (`IMP-037`).
