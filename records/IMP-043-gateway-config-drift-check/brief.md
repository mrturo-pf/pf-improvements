# Brief: gateway config drift check

Date: 2026-12-12

Status: approved; revised on 2026-12-16 after the product and technical intake reviews (both APPROVED WITH CONDITIONS)

Approved: 2026-12-16 by the owner (conversation); the owner decisions listed under the intake conditions are still open

Level: M

Type: operations

Scope: Detect when the live API Gateway configuration differs from the checked-in route map, and document how a configuration is applied and rolled back, so a drift like the one found during IMP-021 cannot persist unnoticed.

## Objective

Detect when the live API Gateway configuration differs from the checked-in route map, and document how a configuration is applied and rolled back, so a drift like the one found during IMP-021 cannot persist unnoticed.

## Non-objectives

- No move to another gateway product or to infrastructure as code (that belongs to the platform improvements).
- No change to routes or security as part of this item.

## Affected repositories

`pf-svc-common` only. The proxy was removed on 2026-12-16 (technical intake): nothing there is needed, and keeping it would make the item Level L (two repositories) and collide with `IMP-056` step 6 on its `docs/operations.md`.

## Current behavior

- **Verified during IMP-021:** the gateway `pf-svc` is updated by hand: an API config is created from the OpenAPI route map with `gcloud api-gateway api-configs create` and the gateway is pointed at it. The first attempt failed because the backend service account was not passed (the default service account does not exist); it had to be read from the previous configuration.
- **Verified:** drift happened. The checked-in route map differed from the live configuration in 43 of 48 paths (it still required the retired API key), and every configuration created from 2026-12-03 onward lacked the backend `deadline` that the first configuration had, so the first request after idle returned `504`. It was repaired by `pf-svc-common` PRs #79 and #80.
- No check detects this kind of drift, and the apply and rollback procedure and the configuration naming are not documented.

Discovered in: `records/IMP-021-multi-user-workspaces/evidence/ordered-end-to-end-run-2026-12-11.md (the lost deadline) and plan.md section 12`.

## Constraints

- Prefer free tooling and a read-only check; no standing cost.
- The check must not need broader permissions than read access to the gateway configuration.
- No new standing identity, service account, workload identity binding or key is created without the owner's explicit approval. The shared `gcp-auth` action falls back to a long-lived key and must not be used for this check.
- The live comparison only reports at first; it is not wired into any deploy, and the proxy deploy is not touched.
- Output and logs never print an address, audience, service account, project or account value (a scheduled run in a public repository is public): differences are reported as path, method, field, and `matches` or `differs`.

## Acceptance criteria

1. A read-only comparator, a repository script in `pf-svc-common` that takes two documents as files (the checked-in route map and the active configuration's source document), reports each difference as path, method and field, and exits `0` (no difference), `1` (differences) or `2` (could not compare, including zero operations compared). It compares, per operation: paths and methods in both directions, the effective security, the backend address, the audience, the deadline (a missing deadline is a difference), and the path translation; plus the referenced security definitions and, at configuration level, whether the backend service account matches an expected value given at run time. Numbers compare as numbers (`60` equals `60.0`), an operation's own setting overrides the top-level one, key order is ignored. Other fields (`parameters`, `responses`, `operationId`, `info`) are out of scope.
2. Two checks, with different owners of the credentials:
   - a pull-request check in CI, blocking from day one and with no cloud access, that runs the comparator's tests and the rules on the checked-in route map (every operation has a deadline between 0 and 300 seconds; one backend address and the audience equals it; every security reference is defined; `/user/internal/*` is absent);
   - a live comparison that is a step of the documented procedure, run by the owner before and after every apply and on a set cadence, in report-only mode. Before an apply, the reported difference is exactly the intended change; after it, zero. A scheduled CI job that reads the live configuration needs a new read-only identity and is a separate Level L step, only with the owner's approval.
3. The apply and rollback procedure is documented in `pf-svc-common` so that someone else can follow it end to end: who runs it (the owner today); how a configuration is named (a date plus the short commit of the merged route map) and how the previous configuration is identified before an apply; the backend service account passed explicitly; rollback by updating the gateway back to the recorded configuration, then running the check; retention (no previous configuration is deleted before the next apply passes); a worked example of adding one route; and how a per-route deadline is set, since the lost-deadline bug was a global default and a route may need more than 60 seconds. It states that the live configuration is never copied into the repository to clear a difference without deciding which side is correct.
4. Sanitized evidence shows: the comparator passing on today's route map against the live configuration; and failing, on a local copy of the route map only (never on the live gateway), for at least a removed deadline and a changed security.

## Intake review conditions (2026-12-16)

- Product: APPROVED WITH CONDITIONS (criteria wording above; a recommendation before `approved`; the Project rank and the roadmap rows updated together). IMP-043 acceptance must not require the `IMP-056` route.
- Technical: APPROVED WITH CONDITIONS (criteria above; Level M holds only inside `pf-svc-common`; the live read needs read-only Cloud Shell confirmations before the recommendation; `pf-tester` writes the comparator contract tests first in `tests/contract/`).
- Owner decisions still open: a CI read identity now (re-level to L) or later; the configuration naming; the retention rule; the live-check cadence; whether the new pull-request check becomes a required check.

## Amendment 1 (2026-12-16): wording required by the recommendation gates

The brief is approved; the acceptance criteria above are read with these changes.

- Criterion 1: the second input is the source document or the full-view configuration description (the backend service account exists only in the latter).
- Criterion 2, first bullet: a pull-request check in CI that fails on any violation from the first merge and has no cloud access; making it a required status check is an owner decision after about two weeks of real pull requests.
- Comparing other `x-google-backend` keys is out of scope and is recorded as a follow-up.
- The slice 4 evidence also records the verified `gcloud` flags and the observed configuration quota and storage cost.
- IMP-043 acceptance does not require the `IMP-056` route; `IMP-056` steps 5 and 7 are the first users of the procedure.

## Amendment 2 (2026-12-16): write-side flags move to the first apply

Decided by the owner during the technical acceptance of 2026-12-16 (option A). The fourth bullet of Amendment 1 is split:

- Done in IMP-043: the read-side `gcloud` calls (gateway listing and `api-configs describe --view=FULL`) are verified and recorded in `evidence/live-compare-2026-12-16.md`.
- Moved to the first real apply (`IMP-056` step 7): verifying the `create`, `gateways update` and rollback flags, and observing the configuration quota and storage cost. That apply adds the checked flags and the observed quota and cost to the IMP-043 evidence. Until then `gateway/README.md` keeps them marked unverified.
- Reason: checking them now would create a real configuration in production. A failed `create` leaves the gateway unchanged and apply step 4 verifies the new configuration before switching.
