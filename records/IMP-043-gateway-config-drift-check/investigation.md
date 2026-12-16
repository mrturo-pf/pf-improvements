# Investigation: gateway config drift check

Date: 2026-12-16

Status: partial; the live read-only checks that the plan's first slice lists are done, and the CI-identity questions are open

Level: M

Scope: Sanitized results of the read-only checks of the live API Gateway configuration, run on 2026-12-16 with the owner's own credentials. No address, audience, service account, project or account identifier is recorded. Nothing was created, changed or deleted.

Related artifacts: `brief.md`; `plan.md`

Approved: n/a

Superseded-by: none

## Results

| Check | Result |
| --- | --- |
| Active configuration | The gateway is active on the configuration named `<api>-20261212-deadline`; six configurations are retained, all active, created between 2026-11-29 and 2026-12-12 |
| Configuration naming | Free-form: `<api>-<YYYYMMDD>` with an optional suffix (`-no-v1`, `-no-v1-auth`, `-health`, `-deadline`); no commit is tied to a configuration |
| Full view | Returns the uploaded OpenAPI document (one document, JSON, base64 in `contents`) and the `gatewayServiceAccount` field, so the comparator can read the source document and the service account without the managed service configuration |
| Live source document versus the checked-in route map | Equal on every compared field: paths and methods (47 paths, 57 operations on both sides), effective security, address, audience, deadline and path translation; the security definitions are equal; `info.version` is equal |
| Deadlines | Every live operation has one; values present: 60 and 300 seconds (the 300 belongs to the long-running reference route) |
| Top-level security or backend | Neither is set on the live document; every operation carries its own backend block |

## Findings

1. There is no drift today: the check the item will build would pass on the current configuration.
2. The operation count in the documentation is wrong in two places: the proxy `docs/operations.md` says 48 paths and 58 operations, and the IMP-021 evidence says 57 operations. The live document and the checked-in map both hold 47 paths and 57 operations. Correcting the proxy documentation is a follow-up for the proxy owner and is not part of this item.
3. The retained configurations do not record which commit of the route map produced them, which is why the brief requires a naming rule that includes the short commit.
4. The comparator can run offline on two files; only the fetch needs cloud access.

## Open

- Whether the viewer role that reads the full view exists for a read-only CI identity, and whether the workload identity provider would admit a `pf-svc-common` workflow (needed only if the owner approves a CI identity).
- The gateway's maximum deadline per route (unverified; the checked-in map uses up to 300 seconds).
- The owner decisions in the brief: CI identity now or later, naming, retention, cadence, whether the pull-request check is required.
