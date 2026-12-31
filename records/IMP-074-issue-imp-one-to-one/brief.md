# Brief: one Issue for each IMP, enforced by the validator

Date: 2026-12-30

ID: `IMP-074`, slug `issue-imp-one-to-one`; `IMP-073` stays reserved for the registration of Issue 185 (its own item, decided by the owner 2026-12-30).

Status: Issue 189 created 2026-12-30; Issue 189 is in Project 1 at Queue rank 18 since 2026-12-30; the recommendation was approved 2026-12-31 (PR 275); brief approval and gate verdicts recorded 2026-12-30; brief approved by the owner 2026-12-30 (version 3); intake review done 2026-12-30 (product approve with conditions, technical approved with conditions, applied). Requested by the owner on 2026-12-30 after finding that `pf-base` Issue 185 has no IMP of its own.

Level: M. One repository (`pf-improvements`); a process rule plus a check in `scripts/validate-improvements.py`; no schema, no HTTP contract, no production system.

Type: process

Scope: `improvements/` only: `README.md` (section "Registering a new improvement", the one place that holds the rule text), `workflow.md` (line 120 now says one Issue represents each improvement; replace it with a link to the README rule), `AGENTS.md` of `improvements/` (one line in the consistency checklist, the manual Project step), `scripts/validate-improvements.py` (the checks and an inline self-check), `backlog/build.py` (the Project comparison), `index.md` (the cross-check and the rows listed in the residuals). `generated/` must NOT change (proof: `--write-generated` then `git diff --exit-code -- generated`). No `.github`, no `.agents` and no `pf-base` file changes; if one is needed the item becomes Level L and the owner publishes it. Companion item: `IMP-073` (registers Issue 185 as an IMP); this item does not depend on it technically, but its validator check must pass after IMP-073 is registered.

Owner decisions of 2026-12-30 (conversation):
- The rule: every Issue of an improvement and every `IMP-XXX` correspond one to one.
- `IMP-012` to `IMP-016` (no Issue; historical) are EXEMPT, by an explicit list.
- The validator enforces the rule, not only the documentation.
- Decisions of 2026-12-30 on the technical intake review: HIST entries must also have an Issue (they all do today); the cross-check of `index.md` and `records/` is in scope, with `IMP-017` to `IMP-020` as a named exception and registered later; the tests are an inline self-check inside the validator (no `.github` change); the `backlog/build.py` Project comparison is added now; `IMP-074` may start while `IMP-044` is unreleased (no technical dependency).
- Two separate IMPs: `IMP-073` registers Issue 185; this one (`IMP-074`) carries the rule and the validator.
- Order: this item is more urgent than `IMP-073` and is executed right after `IMP-044` (Queue rank 18, directly after IMP-044 at 17); the reason given is that more Issues or IMPs without a counterpart may keep being created.

What is true today (read 2026-12-30):
- The manifest has 82 entries: 67 `IMP-*` and 15 `HIST-*`. No two entries share an `issue_url`. `IMP-012` to `IMP-016` have a null `issue_url`.
- `pf-base` Issue 185 is the only Project 1 item without a manifest entry (found with the local Project export; the export is git-ignored and may be stale).
- `records/` holds directories `IMP-017-active-service-name-normalization`, `IMP-018-pf-common-and-gateway-service-renaming`, `IMP-019-gcp-deprecated-artifact-residue-cleanup` and `IMP-020-scheduled-cloud-run-lifecycle-audit` with no manifest entry (verified with ls on 2026-12-30; report only, out of this item's scope; a manifest entry or a cleanup would be a separate item the owner decides).
- Every current `issue_url` already matches `https://github.com/mrturo-pf/pf-base/issues/<n>` (checked 2026-12-30), and the validator has no test file (script-level tests with inline manifests are to be added).
- The validator accepts a null `issue_url` for every entry and does not check duplicates (`scripts/validate-improvements.py`, around lines 84-85); the generated context prints "pending coordination issue" for a null one.
- The README step "Create the Issue from the `Ecosystem improvement` template and add it to the Project" exists, but no document says that the pairing is one to one.

Proposed rule (the exact text is fixed in the recommendation): every improvement has exactly one Issue in `mrturo-pf/pf-base` and every Issue of an improvement has exactly one `IMP-XXX`; the Issue title starts with the ID; the manifest `issue_url` of the entry points to that Issue; an Issue is never shared between two entries and an entry never points to two Issues; `HIST-*` entries are inside the validator checks (they must have an Issue, and the duplicate and URL-pattern checks apply to them); only `IMP-012` to `IMP-016` are exempt, and only from the null check.

Acceptance criteria (the planner and tester make each one verifiable in step 1 of the plan):
1. WHEN `scripts/validate-improvements.py` runs THE SYSTEM SHALL fail if two manifest entries, of any kind (`IMP-*` or `HIST-*`), share the same `issue_url`. (An entry pointing to two Issues cannot occur with a single field; that side is structural.) verify: the inline self-check with two entries sharing a URL, including one HIST entry and one IMP entry (fails).
2. WHEN it runs THE SYSTEM SHALL fail if any entry, `IMP-*` or `HIST-*`, has a null `issue_url`, except the closed constant `NULL_ISSUE_EXEMPT` (`IMP-012` to `IMP-016`), changed only by an owner decision. A null is never a legitimate state for a new entry because the registration order creates the Issue before the manifest entry (README steps 3 and 5). verify: self-check cases: null on a non-exempt IMP (fails), on a HIST (fails), on an exempt entry (passes), and the real manifest (passes).
3. WHEN it runs THE SYSTEM SHALL require every non-null `issue_url` to match `re.fullmatch(r"https://github\.com/mrturo-pf/pf-base/issues/[1-9][0-9]*", value)` after a check that it is a string (not the `re.match` form with `$`, which accepts a trailing newline). Each Issue then has exactly one accepted spelling, so duplicates are compared as plain strings, and a URL counts as seen only after it passes the pattern. verify: self-check cases: trailing slash, `http`, uppercase, query string, fragment, leading zero, another repository, a non-string (all fail); the real manifest passes (77 non-null URLs checked 2026-12-30).
4. The new checks add errors in the existing style and accumulate with the others; `main()` still returns 1 before writing anything; the generated outputs do not change. verify: the real manifest passes and `--write-generated` leaves `git diff --exit-code -- generated` clean; one deliberately broken inline manifest fails with exit code 1 and the expected messages (evidence recorded in the plan).
5. The README holds the rule text once (one Issue for each IMP and one IMP for each Issue; the Issue title starts with the ID, a documented convention the validator cannot see and the `.github/ISSUE_TEMPLATE/improvement.md` title already carries; the exemption list; the HIST rule); `workflow.md` only links to it. verify: the repository's language and links checks, and a search that the rule text exists once.
6. The tests run in CI: an inline self-check in `validate-improvements.py` that runs `validate()` on small inline manifests at the start of `main()` and returns 1 if an expectation fails. It runs in the existing CI step, needs no `.github` change and is written by `pf-agt-coder` as the unit tests that come with the code. verify: a deliberately wrong expectation makes `main()` fail locally.
7. `index.md` and `records/` cross-check (owner decision 2026-12-30): the validator fails if `index.md` shows an Issue (or "Issue pending intake") that disagrees with the manifest for an entry, with `IMP-017` to `IMP-020` (records without a manifest entry) as a named exception list. The rows `IMP-022` and `IMP-023` that say "Issue pending intake" while the manifest gives Issues 45 and 46 are corrected in this item. Registering `IMP-017` to `IMP-020` is a separate later item the owner decides. verify: self-check cases and the real repository passes.
8. Project side: (a) `backlog/build.py` compares the Project export with the manifest by URL only (Project titles and bodies are untrusted text) and lists Project Issues with no manifest entry and manifest Issues missing from the Project; when the export refresh fails it prints that the comparison was NOT checked and never that it passed; no CI step with `gh` (needs a token with `read:project` as a secret in a public repository and a `.github` change; not recommended). (b) The manual step, one line in `improvements/AGENTS.md` and the README: "At registration and at closure, read Project 1 (`gh project item-list 1 --owner mrturo-pf --format json`, through `pf-agt-git`) and confirm that every Issue in it has exactly one manifest entry and every manifest `issue_url` is in the Project; a failed read means not checked." What stays unchecked: an Issue in the Project with no manifest entry between two such reads. verify: a run of `backlog/build.py` against the current export reports Issue 185 until IMP-073 is registered; the failed-refresh message is tested.

Cost (inferred, not measured): about one to one and a half days: the validator checks and self-check, the `backlog/build.py` comparison, three document edits, the `index.md` correction; no infrastructure, no secret.

Non-objectives: no registration of `IMP-017` to `IMP-020` here; no CI step with `gh`; no `.github` change; no new IMP for Issue 185 here (that is `IMP-073`); no change to HIST entries; no Project field changes; no new CLI command for end users; no change to any module repository.

Risks: the CI check cannot see GitHub: a mistyped number that points at another real Issue is caught only if that number is already used by another entry (accepted residual). The registration pull requests of `IMP-072`, `IMP-073` and `IMP-074` touch the roadmap and the manifest: merge them one after the other and regenerate `generated/` each time; the `IMP-073` entry must carry Issue 185 so it passes the new check whichever pull request merges first. After this merge, any open pull request that adds an entry with a null or malformed `issue_url` fails CI: intended.

Rollback: revert the pull request; no data or schema.

Queue rank and roadmap position (owner decision 2026-12-30; product role: no cheaper compliant option exists, ranks are integers and the Project order must agree with the owner's order): Queue rank 18, directly after `IMP-044` (17), roadmap row `6a`. It displaces `IMP-032` (18), `IMP-072` (19), `IMP-025` first slice and every later ranked item by one place. `IMP-073` is ranked 19 right after it when it is registered, which shifts the same items by one more place (two sets of about 28 `pf-agt-git` item-edit commands unless both items are registered together, in descending rank order). The live ranks are re-read at registration and the Project wins on a difference; the roadmap notes of the other items quote ranks and are corrected in the same change that sets this one.

Product-review: approved with conditions (pf-agt-product-owner, 2026-12-30, intake round 1; conditions applied)

Tech-review: approved with conditions (pf-agt-tech-lead, 2026-12-30, intake round 1; conditions applied)

Approved: 2026-12-30 by the owner (brief v3, Level M; the recommendation gates and the later owner approvals are still required)

Superseded-by: none
