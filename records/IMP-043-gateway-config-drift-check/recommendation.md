# Recommendation: gateway config drift check

Date: 2026-12-16

Status: designed; amended on 2026-12-16 after the product and technical gates (both APPROVED WITH CONDITIONS); approved by the owner on 2026-12-16

Level: M

Scope: A read-only comparator script and a pull-request check in `pf-svc-common`, plus the documented apply, check and rollback procedure for the API Gateway configuration, so a drift like the one found during IMP-021 cannot persist unnoticed.

Related artifacts: `brief.md` (approved 2026-12-16, intake conditions); `plan.md`; `investigation.md` (live read-only checks of 2026-12-16); `records/IMP-021-multi-user-workspaces/evidence/ordered-end-to-end-run-2026-12-11.md`; `records/IMP-056-ecosystem-billing-report/plan.md` step 7 and `recommendation.md` section 9

Product-review: APPROVED WITH CONDITIONS (2026-12-16; an input to the owner's approval, see section 16)

Tech-review: APPROVED WITH CONDITIONS (2026-12-16; an input to the owner's approval, see section 16)

Approved: 2026-12-16 by the owner (conversation)

Superseded-by: none

## 1. Executive recommendation

Build three things, all in `pf-svc-common`, with no cloud identity:

1. `scripts/gateway_route_drift.py`: a stdlib-only comparator with two modes:
   - `compare`: two files, the eight fields of criterion 1;
   - `rules`: the checks on the checked-in route map alone.
2. A pull-request workflow, `CI / Gateway route map`. It runs the contract tests and `rules`, with no cloud access.
3. The procedure in `gateway/README.md`. The owner runs the live `compare` from Cloud Shell before and after every apply.

| Option | Verdict |
| --- | --- |
| A. Checklist in the README only | Rejected. The IMP-021 drift covered 43 paths and one lost field on every operation, which nobody saw by eye. A sync done by hand (PR #79) carried the lost deadline into the repository (`ordered-end-to-end-run-2026-12-11.md:37-39`). |
| **B. Comparator + pull-request check + owner-run live check (recommended)** | Zero standing cost and no new identity. It covers criteria 1 to 4. |
| C. B plus a scheduled CI live check | Deferred. It needs a new read-only identity (brief constraints; investigation "Open"), which makes it a separate Level L item. |

Narrowed against the brief: none. Extended against the brief: the live input may be the full-view configuration output, not only the decoded source document (section 4, contradiction C2).

### Owner decisions: proposals, not answers

| # | Decision | Proposal | Cheaper alternative considered |
| --- | --- | --- | --- |
| 1 | CI read identity | **Later**, as a separate Level L item, and only if the owner-run cadence proves insufficient | Never. This is the state the proposal starts from anyway |
| 2 | Configuration naming | **`<api>-<YYYYMMDD>-<short commit>`**: UTC date of the apply, plus `git rev-parse --short=7` of the merged `main` commit that holds the route map. A second apply of the same commit on the same day reuses the existing configuration only if its verify-before-switching check gives exit 0 (including the service account); otherwise it creates `<api>-<YYYYMMDD>-<short commit>-r<n>`. Nothing is deleted. The six existing names are kept, because configurations cannot be renamed (inferred). | Free-form names with the commit recorded only in evidence. Rejected, because criterion 3 already requires the commit in the name |
| 3 | Retention | **Never delete the previous configuration before the next apply has passed its post-check.** Nothing is deleted automatically. After that, the owner may delete configurations older than the previous one. Cost of keeping them: zero (**unverified**: no storage charge for API configurations was found, and a per-API configuration quota may exist) | Keep only the current and previous configurations (less clutter, same safety) |
| 4 | Live-check cadence | **Before and after every apply, plus weekly**; the expected service account for the weekly and rollback runs comes from an owner-held file, not from the configuration being checked (section 4) | Only before and after an apply. A change made outside the procedure (console or CLI) would then show up only at the next apply. The weekly run costs about two minutes |
| 5 | Required status check | **Not required at first.** The job still fails red on any violation from day one (criterion 2: "blocking"). After two weeks of real pull requests, the owner decides from the run history. Every PF repository already has required checks (root `AGENTS.md`, "Repository contribution workflow"; here `Documentation language` and `Documentation links`, `modules/pf-svc-common/AGENTS.md:112`). Adding a required check is the owner's branch-protection action | Make it required at once (the cheapest path, but it settles decision 5 before there is any evidence) |

## 2. Current-code evidence

- Route map (`modules/pf-svc-common/gateway/openapi/pf-svc-gateway-proxy.json`):
  - Swagger 2.0 (`:2`), no path-level keys other than methods, 57 operations.
  - Every operation carries its own `x-google-backend` with `address`, `jwt_audience`, `path_translation` and `deadline` (example `:27-32`).
  - One distinct proxy address. `jwt_audience` equals it on all 57 operations (counted; values not recorded here).
  - 56 deadlines are `60.0` and one is `300.0` (`POST /reference/sync`, `:1361-1368`).
  - Neither top-level `security` nor top-level `x-google-backend` is set.
  - Security: 12 operations reference `identity_platform`, `GET /health` has explicit `"security": []` (`:44`), and 44 operations have no `security` key (counts corrected by the technical review; the first draft said 13 and 43).
  - `securityDefinitions` holds only `identity_platform` (`:1804-1812`).
  - No `/user/internal` path.
  - So `rules` passes on today's map (inferred from these counts, not run).
- Live state: no drift today. 47 paths and 57 operations on both sides. The full view returns one JSON document, base64-encoded in `contents`, plus `gatewayServiceAccount`. The active configuration is `<api>-20261212-deadline` (`investigation.md`).
- `gateway/README.md:20-29` lists 6 routes out of 57 operations and still calls the setup a proof of concept (`:3-4`). It is stale. `:46-52` already states the deadline rule.
- Script conventions:
  - `scripts/check_docs.py:1-19`: module docstring, stdlib only, `argparse`, a frozen `dataclass` finding, defined exit codes;
  - `scripts/tests/test_check_docs.py:1-15`: `unittest`, `sys.path` insert, temporary fixtures.
- Pull-request checks:
  - `docs-check.yml:1-22` and `language-check.yml:1-24`: `pull_request` to `main`, `workflow_dispatch`, `permissions: contents: read`, `actions/checkout@v7` (a moving tag, not a commit pin);
  - `docs-check.yml:20` runs `unittest discover -s scripts/tests` only.
- `modules/pf-svc-common/AGENTS.md`:
  - invariants: fail clearly, no silent fallback (`:32-33`), never print secrets (`:37-38`);
  - validation commands (`:88-94`);
  - no `tests/contract/` rule yet. The root `AGENTS.md` ("Contract and acceptance tests") requires the module to document it when first created.
- Security triggers (`.agents/shared/security-triggers.md:11-18`): the change matches gateway route maps and OpenAPI, deadlines, `.github/workflows/**`, file paths taken from input, and output. So `pf-security-reviewer` runs. Domain triggers: no match.

## 3. Placement

Not applicable (no domain, application or infrastructure layers). `pf-svc-common` is not a service (`AGENTS.md:12-13`). Files:

- `scripts/gateway_route_drift.py`
- `tests/contract/test_gateway_route_drift.py`
- `.github/workflows/gateway-route-map.yml`
- `gateway/README.md`
- one validation line in `AGENTS.md`

## 4. Comparator contract (`scripts/gateway_route_drift.py`)

Interface: a repository development script, not a product CLI.

    python3 scripts/gateway_route_drift.py compare <route-map.json> <live.json>
    python3 scripts/gateway_route_drift.py rules <route-map.json>

### Input rules

Parsing:

- JSON only.
- Numbers are parsed with `parse_float=Decimal`.
- `NaN` and `Infinity` are rejected through `parse_constant`.
- Duplicate keys are rejected through `object_pairs_hook`, because a duplicate path would otherwise hide an operation.
- YAML or any other non-JSON text gives exit 2.
- The same parser (duplicate keys, `Decimal`, `NaN` and `Infinity` rejected) applies to the decoded `contents` of a full-view description, not only to the file.
- Strings taken from input are printed, so they are validated first: a path must match `^/[A-Za-z0-9._~{}/-]*$` (no newline, no `:`), and a security definition name must match `[A-Za-z0-9_.-]+`. A path or name that fails gives exit 2 with `error invalid-path` or `error invalid-name`. Method keys come from the fixed set.
- `main()` has one top-level handler: any uncaught exception (including a deeply nested document) prints `error internal` and exits 2, with no traceback, because a traceback can quote a value. This fails clearly and is not a silent fallback.

Which document is which:

- A file with `swagger == "2.0"` is an OpenAPI document.
- A file with `openapiDocuments` is a full-view configuration description. It must hold exactly one document. Its `contents` is decoded with stdlib `base64` and must parse as above. Its `gatewayServiceAccount` is read for the configuration-level check.
- Anything else gives exit 2.

Operation keys:

- Methods are `get put post delete options head patch`.
- Path-level `parameters` and `x-*` keys are ignored.
- Any other path-level key (`$ref`, an upper-case method) gives exit 2. It is never skipped.

### Effective values

- **Security:** the operation's `security` if the key is present, even as `[]`; else the top-level `security`; else `[]`. Swagger 2.0 semantics are kept: the list means OR and the schemes inside one requirement object mean AND. Each requirement is a frozenset of (name, sorted scope tuple), and the list is compared as a set of those frozensets, so `[{a, b}]` (a AND b) differs from `[{a}, {b}]` (a OR b), and `[{}]` differs from `[]`. Scope order inside a requirement is ignored.
- **Backend:** the operation's `x-google-backend` replaces the top-level block as a whole. Per-key merging is **unverified** against vendor behavior. Neither side uses a top-level block today, so this has no live effect.
- **Numbers:** `Decimal` equality, so `60` equals `60.0`. A boolean, string or other non-number deadline gives exit 2; `bool` is rejected explicitly before any numeric check, because it is an `int` subclass.
- Key order is ignored.

### Compared fields (criterion 1)

1. Operation presence, in both directions (paths and methods).
2. Effective security.
3. Backend `address`.
4. Audience (`jwt_audience`).
5. `deadline`. Missing on either side, or on both, is a difference.
6. `path_translation`. No default is inferred, so absent differs from present.
7. Referenced `securityDefinitions`, compared as whole objects by name, over the union of the definitions referenced on either side; one referenced on a single side is a difference.
8. `gatewayServiceAccount` against the expected value. Only when `<live.json>` is a full-view description.

Out of scope: `parameters`, `responses`, `operationId`, `info`, and the other `x-google-backend` keys (see Q-T2).

### Expected service account

- It is read from the environment variable `PF_GATEWAY_EXPECTED_SERVICE_ACCOUNT`, never from argv.
- A full-view input without the variable, or with it empty, gives exit 2. It is never silently skipped.
- With an OpenAPI input, the output prints the line `skipped config gatewayServiceAccount`.
- The expected value must be independent of the configuration being checked. At apply steps 4 and 6 it is the previous configuration's account, which proves the account carried over (the IMP-021 failure). For the weekly and rollback runs, reading it from the configuration under test would make the check vacuous, so it comes from a mode-600 file in the owner's Cloud Shell home, written at step 1 of the last verified apply; a missing file gives exit 2.

### Output

Output goes to stdout. Paths, methods, field names and reason codes only, never a value:

    differs POST /reference/sync deadline
    differs GET /income/payroll deadline missing-in-live
    only-in-repo POST /billing/reports/daily
    only-in-live GET /old/route
    differs securityDefinitions identity_platform
    matches config gatewayServiceAccount
    rule-failed POST /x deadline
    result operations=57 differences=1

Errors go to stderr as `error <code>`. The codes are `unreadable`, `not-json`, `duplicate-key`, `not-swagger-2`, `document-count`, `invalid-base64`, `invalid-number`, `no-operations`, `expected-service-account-missing`, `unknown-path-key`, `invalid-path`, `invalid-name` and `internal`. A parser exception message is never printed, because it can quote content.

### Exit codes

- `0`: no difference and at least one operation compared on each side.
- `1`: at least one difference (or one rule failure).
- `2`: could not compare, including zero operations on either side.
- `2` takes priority over `1`. Zero operations is never `0`. On exit 2 no `result` line is printed, so an error can never look like a clean run.

### `rules` mode (criterion 2, pull-request check)

1. At least one operation.
2. Every operation has a numeric deadline with `0 < deadline <= 300`. The gateway's own maximum is unverified (`investigation.md`).
3. Exactly one distinct effective backend address, and `jwt_audience` equals it on every operation.
4. Every security reference, at operation or top level, is defined in `securityDefinitions`.
5. No path equals `/user/internal` or starts with `/user/internal/`.

### Live fetch (owner, Cloud Shell; flags **unverified** until the first run)

    (
      set -euo pipefail; umask 077
      W="$(mktemp -d)"; trap 'rm -rf -- "$W"' EXIT
      ACTIVE="$(gcloud api-gateway gateways describe "$GATEWAY" --location="$REGION" --project="$PROJECT" --format='value(apiConfig)')"
      case "$ACTIVE" in */apis/"$API"/configs/*) ;; *) echo "active configuration is not of $API" >&2; exit 2 ;; esac
      gcloud api-gateway api-configs describe "${ACTIVE##*/}" --api="$API" --project="$PROJECT" --view=FULL --format=json >"$W/live.json"
      rc=0; PF_GATEWAY_EXPECTED_SERVICE_ACCOUNT="$SA" python3 scripts/gateway_route_drift.py compare gateway/openapi/pf-svc-gateway-proxy.json "$W/live.json" || rc=$?
      echo "exit=$rc"
    )

How the fetch handles values:

- The shell never uses `set -x`. The subshell, `set -euo pipefail` and the `trap` remove the temporary file even on Ctrl-C. The exit code is captured with `rc=0; ... || rc=$?`.
- Decoding happens inside the script, so the document never passes through the terminal.
- The active configuration is resolved from the gateway as a full resource name, and its API segment must equal `$API`, so a same-named configuration of another API cannot match; it is never taken as "the newest configuration".
- `$SA` is read once, from the previous configuration, by command substitution and is never echoed (section 6, step 1). The check proves the service account carried over, which was the IMP-021 failure (`brief.md`).

## 5. Error and rollback matrix

| Situation | Exit | Owner action |
| --- | --- | --- |
| Pre-apply difference equals the intended change | 1 | Proceed |
| Pre-apply difference has more or other lines | 1 | Stop. Decide which side is correct; never copy live into the repository to clear it |
| New configuration, before switching: any difference | 1 | Stop. Do not switch; the gateway is unchanged |
| Post-apply: any difference | 1 | Roll back (section 6) |
| Cannot compare (YAML, two documents, no contents, missing service account) | 2 | Stop. Never treat it as a pass |

Idempotency: a create fails if the name exists. When the existing configuration was created from the same commit, reuse it only if its verify-before-switching check gives exit 0, including the service account; otherwise create `<api>-<YYYYMMDD>-<short commit>-r<n>` and delete nothing. New names end in seven hexadecimal characters, so they cannot clash with the existing suffixes.

## 6. Procedure text for `gateway/README.md` (replaces `:18-29`; keeps `:42-60`)

Proposed section headings: "Route map", "Who applies", "Naming", "Apply", "Rollback", "Retention", "Adding one route", "Per-route deadline", "Never copy live into the repository". The text also removes the "proof of concept" wording (`:3-4`, `:54-60`) and reviews lines `:30-41`.

- **Who:** the owner, from Cloud Shell, with their own credentials. Placeholders: `<project>`, `<api>`, `<gateway>`, `<region>`. No value is committed.
- **Route map:** `openapi/pf-svc-gateway-proxy.json` is the list of routes. No list is repeated in the README. Merging the route map does **not** apply it. Until the apply, the live check reports the merged change as a difference.
- **Steps:**
  0. Merge the route-map pull request. Then `git fetch` and check that `git diff --quiet origin/main --` succeeds and `HEAD` equals `origin/main`, so the comparator that runs is also the one on `main`. `C="$(git rev-parse --short=7 origin/main)"`.
  1. Record the previous configuration and its service account:
     - `PREV` = the gateway's active configuration;
     - `SA` = `gatewayServiceAccount` of `PREV`, read into a variable, never printed;
     - write `PREV` to a second mode-600 file for the rollback (configuration names carry the real API name, so they stay out of public evidence);
   - check `[[ -n "$PREV" && -n "$SA" ]]` before step 3, because an empty `--backend-auth-service-account` repeats the IMP-021 failure, and resolve `PREV` as a full resource name whose API segment equals `<api>`;
   - write `SA` to the mode-600 file used by the weekly and rollback checks.
  2. Pre-check: `compare` the repository map against `PREV`'s full view. The lines must be exactly the intended change, written in the pull request.
  3. Create: `gcloud api-gateway api-configs create "<api>-$(date -u +%Y%m%d)-$C" --api=<api> --openapi-spec=gateway/openapi/pf-svc-gateway-proxy.json --backend-auth-service-account="$SA" --project=<project>`. The service account is always passed explicitly (`brief.md`).
  4. Verify before switching: `compare` against the new configuration's full view. It must give exit 0, and the new configuration's state must be ACTIVE.
  5. Apply: `gcloud api-gateway gateways update <gateway> --api=<api> --api-config=<new> --location=<region> --project=<project>`.
  6. Post-check: resolve the active configuration again. It must equal the new one, and `compare` must give exit 0.
  7. Call the changed route once through the gateway and record the expected status.
  8. Record in public evidence only the commit, the date, and the exit codes of each check. No configuration names and no values.
- **Rollback:**
  - `gateways update` back to `PREV`, then run the check. The difference must equal the intended change, reversed.
  - Open a revert pull request of the route map. After it merges, the check must give exit 0.
  - Until then the drift is known and recorded.
- **Retention:** per decision 3.
- **Worked example: add one route with a per-route deadline.** Use a hypothetical route `POST /<service>/<route>` (not IMP-056's route; product condition, `brief.md`). Copy an existing operation's `x-google-backend`. Set `"deadline": 150.0` and set `security` explicitly. Open the pull request; the `rules` check passes. Apply it with steps 0 to 8; at step 2 the expected line is `only-in-repo POST /<service>/<route>`.
- **Per-route deadline:**
  - Every operation sets its own deadline. The gateway default (about 15 s) is never relied on (`README.md:46-52`).
  - Order the timeouts: caller timeout < gateway deadline <= proxy and Cloud Run timeout. This is the pattern IMP-056 uses with 120 < 150 <= 300 (inferred as a general rule).
  - Values above 300 fail `rules`. 300 is the proxy and Cloud Run timeout (proxy `deploy.yml:98`, `deploy-reusable.yml:618`, proxy upstream timeout `main.py:747`), not a verified gateway maximum: if the gateway's maximum is lower, the create step fails and the gateway stays unchanged (inferred). A 300-second route has no headroom, because the proxy's token introspection can take up to 30 seconds first (`main.py:200`). The constant duplicates the proxy timeout and must change with it (debt).
- **Never copy live into the repository:** a difference is resolved by deciding which side is correct. PR #79 copied live into the repository and carried the lost deadline with it (`ordered-end-to-end-run-2026-12-11.md:37-39`).

## 7. Tests first (`pf-tester`, `modules/pf-svc-common/tests/contract/test_gateway_route_drift.py`)

Method: black-box tests through `subprocess` with `sys.executable`. Fixtures are the checked-in map plus deep-copied changes made inside each test. The full-view fixture is built in-test, with the synthetic service account `backend@example.invalid`. No real value is hard-coded. The operation count is computed from the fixture, not hard-coded as 57, so the IMP-056 route does not break the tests.

1. The map against itself: exit 0, `differences=0`, operations greater than 0.
2. One operation changed per field (security, address, audience, deadline changed, deadline removed, path translation): exit 1, and one line naming method, path and field.
3. A path or a method missing in either direction: exit 1, `only-in-repo` or `only-in-live`.
4. `60` against `60.0`: exit 0. A string or boolean deadline: exit 2.
5. Effective security:
   - `[]` against an absent key with no top-level `security`: equal;
   - inherited top-level against the same explicit value: equal;
   - `[]` overriding the top level: differs;
   - requirement order ignored.
6. Backend inheritance: a top-level block against the same block per operation: equal.
7. Key order ignored. Changes to `parameters`, `responses`, `operationId` or `info`: exit 0.
8. A referenced `securityDefinitions` entry changed: exit 1. An unreferenced one changed: exit 0.
9. Exit 2 for each of:
   - missing file, empty file, invalid JSON, YAML text, a duplicate key;
   - not Swagger 2.0, `paths: {}` on either side;
   - full view with 0 or 2 documents, bad base64;
   - full view without the expected service account.
10. Service account matches: exit 0 and `matches`. Mismatch: exit 1 and `differs`.
11. In every case, including errors, stdout and stderr never contain the fixture's address, audience, issuer or service account (read from the fixture at runtime). Every stdout line matches the output grammar.
12. `rules` passes on today's map. It fails (exit 1) on a copy with:
    - a missing deadline, a deadline of 0 or 301;
    - a second address, an audience different from the address;
    - an undefined security reference;
    - an added `/user/internal/x`.

Additions from the technical gate:

13. Requirements keep AND against OR: `[{a, b}]` against `[{a}, {b}]` exits 1; `[{}]` against `[]` exits 1; scope order inside a requirement is ignored.
14. `NaN`, `Infinity` and duplicate keys exit 2 both at file level and inside the decoded `contents`. `true` against `1` as a deadline exits 2.
15. A path with a newline or `:` and a bad definition name exit 2 and forge no line. On exit 2 there is no `result` line, and stderr never contains `Traceback` (prove it with a deeply nested document).
16. A security definition referenced on one side only is a difference.
17. `rules`: 300 passes; 300.0001, negative values and an undefined top-level security reference fail.
18. An empty or missing service-account variable exits 2.
19. A CI run that discovers zero tests fails.

Exit for this step: the tests are written and fail for the right reason (the script does not exist). `pf-coder` cannot edit them (root `AGENTS.md`, "Contract and acceptance tests").

## 8. Docs, OpenAPI, Postman, workflow synchronization

- Workflow `.github/workflows/gateway-route-map.yml`:
  - workflow name `CI / Gateway route map`, job name `Gateway route map`. This does not collide with `Documentation language` or `Documentation links`;
  - triggers `pull_request` to `main` and `workflow_dispatch`;
  - **no path filter**: it takes seconds, gives decision 5 its history, and never leaves a required check pending if the owner later makes it required. Alternative: filter on `gateway/**`, `scripts/gateway_route_drift.py`, `tests/contract/**` and the workflow file;
  - `permissions: contents: read`;
  - `actions/checkout@v7` as in the existing workflows, with `persist-credentials: false` (contradiction C3; technical gate Q-T1: pinning one SHA only in the least-privileged job adds a stale pin and almost no protection, so pinning across the repository is a follow-up);
  - system `python3`, no setup action, no secrets, no cloud authentication;
  - steps: `python3 -m unittest discover -s tests/contract`, then `python3 scripts/gateway_route_drift.py rules gateway/openapi/pf-svc-gateway-proxy.json`. A run that discovers zero tests fails.
- `AGENTS.md` (pf-coder): add the `tests/contract/` folder and its discover command to "Validation" (`:88-94`).
- `README.md:15`: unchanged.
- OpenAPI: no route change (non-objective).
- Postman: not applicable, no contract change.
- Follow-ups handed over (`plan.md`): the proxy `docs/operations.md` counts (48/58) and the `X-API-Key` parameters (IMP-037).

## 9. Rollout and rollback

| # | Slice | Rollback |
| --- | --- | --- |
| 1 | `pf-tester`: contract tests (section 7) | Revert; nothing runs them yet |
| 2 | `pf-coder`: script, workflow, `AGENTS.md` line, in the same branch and pull request as slice 1 | Revert the pull request; no cloud effect |
| 3 | `pf-coder`: `gateway/README.md` procedure (section 6) | Revert |
| 4 | [OP] Owner: live `compare` against the active configuration (exit 0 expected). Induced differences (deadline removed, security changed) **on a local copy only**, never on the live gateway, compared with `compare <copy> <original>` (exit 1). Sanitized evidence in `records/IMP-043-.../evidence/`, which also records the verified `gcloud` flags and the observed configuration quota and storage cost | Read-only; nothing to undo |
| 5 | Records, roadmap and Project together; the coordination Issue | Revert |

Observability: the script's exit code and lines. Nothing is logged in the cloud.

## 10. Cost

- Infrastructure: none. GitHub-hosted runs on a public repository are free; each run takes seconds.
- API/provider usage: a few read calls to the API Gateway management API per check (free, inferred). Keeping configurations: zero cost (**unverified**; see decision 3).
- Data operations: none.
- Engineering and operations:
  - one stdlib script of about 200 lines (estimate), its tests, a workflow and README text;
  - owner time of about 5 minutes per apply and 2 minutes per week.

Cheaper alternatives:

- Do nothing: rejected, because drift happened and caused `504`s.
- Checklist only: rejected (section 1).
- Script run by hand with no pull-request check: it saves one workflow file but fails criterion 2.
- Fold the steps into `docs-check.yml`: it saves one file, but the gateway check would become part of the required `Documentation links` check at once, which settles decision 5. Rejected for now.
- Scheduled CI check: needs an identity (Level L), deferred.

## 11. Risks

- **False positives:** vendor reformatting of the source document. Low: the full view returned the uploaded document and compared equal (`investigation.md`). Numbers are normalized.
- **A gateway-generated or new `x-google-backend` key** (for example one that disables backend authentication) is not compared, so it could be a false negative (Q-T2).
- **A YAML or multi-document configuration** uploaded by hand gives exit 2, never a pass. The procedure always uploads the JSON file.
- **The full-view format is vendor behavior that is not documented as a contract.** If `contents` disappears, the check gives exit 2, not 0. Field paths and flags were checked once, by hand (unverified as a contract).
- **First real use is IMP-056 step 7** (`POST /billing/reports/daily`, deadline 150 s, no `security`). The procedure has not been exercised yet. Section 6, step 4 (verify before switching) makes the first use safe without a rehearsal. Expected pre-check line: `only-in-repo POST /billing/reports/daily`.
- **The weekly cadence depends on the owner's memory**; there is no automation.
- **A pull-request check that fails from day one can block a pull request** if the map violates a rule. Today it passes (inferred, section 2).
- **Pre-existing exposure:** the public route map already carries the direct proxy address and the project-scoped issuer and audience (`:28-29`, `:1809-1811`). The comparator never prints them. Publishing them is outside this item; flagged to `pf-security-reviewer`.

## 12. Contradictions and inferences

- C1: brief criterion 2 says the check is "blocking from day one", but a non-required check does not block a merge. Resolved by a dated brief amendment: the check fails on any violation from the first merge and has no cloud access; making it a required status check is an owner decision after about two weeks of real pull requests (decision 5).
- C2: criterion 1 says the second input is the "source document", but the service-account field exists only in the full-view description. The second file may be either.
- C3: the plan says "pinned actions", but the repository uses the moving tag `@v7`. Decided at the technical gate: keep `@v7` with `persist-credentials: false`; the plan wording is amended.
- C4: `pf-svc-common/AGENTS.md` has no `tests/contract/` rules, and existing CI does not discover that folder. Added in slice 2.
- C5: decisions 2 and 3 are already constrained by criterion 3.
- C6: the brief's "43 of 48 paths" may carry the count error the investigation found (47 today). Unverified.
- Inferred or unverified: the `gcloud` flags and field names; whether configurations can be renamed; per-key `x-google-backend` merging; the gateway's maximum deadline; configuration storage cost and quota; that `rules` passes today (from counts, not run).

## 13. Blocking conditions

| Before | Condition |
| --- | --- |
| Approval | Product, then technical gate; the owner answers decisions 1 to 5 (or adopts the proposals); C1 resolved in writing |
| Code | `pf-tester` tests failing for the right reason; no other open IMP-043 or IMP-056 step-5 branch editing the same `pf-svc-common` files |
| IMP-056 step 5 (shared deploy) | No open IMP-043 branch in `pf-svc-common` (in practice, slices 1 to 3 merged) |
| IMP-056 step 7 | IMP-043 released after both acceptance gates: comparator, workflow and README merged; slice 4 evidence recorded with exit 0 live and exit 1 on the induced copies; IMP-056's proxy step deployed (`IMP-056 recommendation.md` section 14) |

## 14. Reviewers at implementation

- `pf-reviewer` on each diff.
- `pf-security-reviewer` in parallel. Triggers: gateway OpenAPI and docs, deadlines, `.github/workflows/**`, file paths taken from input, and output.
- `pf-domain-reviewer`: not triggered.
- Then the technical acceptance gate, then the product acceptance gate; the owner closes.

## 15. Final decision and gate questions

Recommend option B with the contract above.

For the product owner:

- Q-P1: Adopt the five proposals as written, especially "fails from day one, not required for two weeks"?
- Q-P2: Is a weekly owner-run check acceptable without a reminder automation?
- Q-P3: Is the hypothetical worked example enough for criterion 3, given that IMP-043 acceptance must not depend on the IMP-056 route?

For the tech lead:

- Q-T1: Pin `actions/checkout` by SHA in the new workflow while the existing ones use `@v7`, or follow the repository convention?
- Q-T2: Should `compare` also report changes to other `x-google-backend` keys (for example `disable_auth` or `protocol`)? This extends criterion 1.
- Q-T3: Is `0 < deadline <= 300` the right rule while the gateway maximum is unverified?
- Q-T4: Accept the full-view description as the second input (C2), and the environment variable for the expected service account?
- Q-T5: One pull request for slices 1 and 2 (tests committed first), or two?

## Implementation checklist

- [x] Gates passed; owner decisions recorded
- [x] `pf-tester`: `tests/contract/test_gateway_route_drift.py` (section 7), failing for the right reason
- [x] `pf-coder`: `scripts/gateway_route_drift.py`, `.github/workflows/gateway-route-map.yml`, `AGENTS.md` validation line; local validation (`AGENTS.md:88-94` plus the contract discover)
- [x] `pf-coder`: `gateway/README.md` procedure; stale list removed
- [x] Reviews: `pf-reviewer` and `pf-security-reviewer`
- [x] [OP] Live check and induced differences on a local copy; sanitized evidence (`evidence/live-compare-2026-12-16.md`)
- [ ] Roadmap rows and Project updated together; follow-ups handed over

## 16. Gate results and conditions (2026-12-16)

Both verdicts are inputs to the owner's approval, not the approval.

- Product: APPROVED WITH CONDITIONS. All five proposals adopted; the `rules` mode, the 300-second cap, the service-account check and the weekly cadence are not additions; Q-T2 (other `x-google-backend` keys) is out of scope as a follow-up; Q-P1 to Q-P3 answered yes; the weekly check needs only a calendar reminder outside the repository.
- Technical: APPROVED WITH CONDITIONS. Option B is sound and minimal. A design bug in the first draft was fixed above (security requirements flattened, which hid AND against OR changes), together with the output-forgery rules, the shell and procedure fixes, the independent source of the expected service account, and the corrected security counts. Q-T1: keep `@v7`. Q-T3: `0 < deadline <= 300` accepted with the limits stated in section 6. Q-T4: accepted. Q-T5: one pull request for slices 1 and 2, with the tests commit first; the README may share it or follow it, never before the script.

Blocking before code: the owner approves the amended records; `pf-tester` tests fail for the right reason (script missing, never skipped); no other open `pf-svc-common` branch touches these files.

Follow-ups, each needing an owner: other backend keys (Q-T2); pinning actions across `pf-svc-common`; the duplicated 300 constant; the weekly check depends on a reminder; the proxy `docs/operations.md` counts and the `X-API-Key` parameters (IMP-037).

Owner decisions still open: decisions 1 to 5 of section 1 (both reviewers adopt the proposals); where the expected service account lives for the weekly check (proposal: an owner-held mode-600 file); `@v7` against a commit pin (proposal: `@v7`); whether the README shares the pull request.

Reviewers at implementation: `pf-reviewer` and `pf-security-reviewer`; `pf-domain-reviewer` and `pf-architect` are not needed.

Owner decisions of 2026-12-16 (conversation): the owner agreed with the recommendations, so the proposals of section 1 are adopted as decisions 1 to 5 (CI read identity later, as a separate Level L item; naming `<api>-<YYYYMMDD>-<short commit>` with the `-r<n>` rule; never delete the previous configuration before the next apply passes; live check before and after every apply plus weekly; the pull-request check not required at first); the expected service account for the weekly check lives in an owner-held mode-600 file; `actions/checkout@v7` with `persist-credentials: false`. The owner did not choose whether the README shares the pull request; the technical gate's rule stands (it may share it or follow it, never before the script). Code still waits for the "blocking before code" conditions of section 16.
