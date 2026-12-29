# Plan: `pf-agt-git` adds an Issue to the Project and sets its Queue rank

Date: 2026-12-22

Status: registered 2026-12-22; approved 2026-12-23; gates returned (approved with conditions); Project Status In Progress 2026-12-24; step 0 done except the pull-request-number probe; steps 1 to 3 done in the working tree (uncommitted); step 4 (publish, live probe) waits for the owner's order

Level: L

Scope: Ordered steps for the two fixed forms of `brief.md`, reusing the structure of `IMP-062`. Steps labeled [OP] are run by the owner or by the main session on the owner's explicit order.

Related artifacts: `brief.md` (criteria 1 to 13); `records/IMP-062-pf-git-project-status/plan.md`.

## Dependencies

- After `IMP-062` (released).
- Never in parallel with `IMP-059`, `IMP-063` slice 1 or `IMP-064` on the same `pf-base` files.

## Step 0: tool facts [OP]

Run 2026-12-23 by the main session on the owner's order ("Hagamos primero el paso 0"); no ids or secrets recorded.

- [x] `gh version`: `gh version 2.108.0 (2026-12-16)`.
- [x] `gh project field-list 1 --owner mrturo-pf`: field `Queue rank`, type `ProjectV2Field` (a plain field, not single-select); the 40 ranked items of the export hold integers from 1 to 40, so a rank range of 1 to 999 covers them.
- [x] `gh project item-add --help`: usage `gh project item-add [<number>] [flags]`; flags `--format`, `--jq`, `--owner`, `--template`, `--url` ("URL of the issue or pull request to add to the project"). It accepts issue and pull-request URLs.
- [x] `gh project item-edit --help`: selects the item by `--url` (issue or pull request) with `--field`; `--number float` is declared (the guard must narrow it to a plain integer); `--id`, `--field-id`, `--project-id`, `--single-select-option-id`, `--iteration-id`, `--text`, `--date`, `--clear`, `--body`, `--title`, `--format`, `--jq`, `--template` also exist and stay refused.
- [x] `item-edit --field "Queue rank" --number 99` on Issue 136 (not in Project 1): exit 1, message "is not an item in project 1; add it first with `gh project item-add`"; item count 72 before and after, nothing added.
- [x] `item-add` on Issue 151 (already in Project 1): exit 0, stdout is one item node id only (no issue title or body); item count 72 before and after and the item's Queue rank unchanged (10), so no duplicate is created. The stdout is an id, so the follow-up about issue text reaching the agent does not apply.
- [x] `item-add` with an `/issues/N` URL whose N is a pull-request number (owner decision 2026-12-23: probe it live): run 2026-12-24 through `pf-agt-git`; the guard accepted it and a stray item was created (see Live probe).
- [x] Rank range (1 to 999) and flag sets recorded in the brief as Amendment 1, 2026-12-23.

## Step 1: tests first (`pf-base`)

In `.claude/hooks/tests/test_git_guard.py` (a guard path: written by the main session or the owner), red before the guard changes:

- [x] Accepted: each form, with and without the `unset ... &&` prefix; the `ask` text shows the URL and the rank.
- [x] Refused, one test each: every other `gh project` verb, every flag outside the allowlist, `=` spellings, repeated and missing flags, project number other than `1`, owner other than `mrturo-pf`, a repository other than `pf-base`, a field other than `Queue rank` with `--number`, and the URL shapes of `IMP-062` condition 6.
- [x] Rank: zero, negative, decimal, empty, leading zero, over range, non-numeric, quoted oddities.
- [x] Redirection and other shell operators; existing `IMP-062`, `IMP-058`, `gh pr` and `gh run list` tests unchanged and passing.

## Step 2: guard and role text [OP]

- [x] `git_guard.py`: extend `gh_project_problem` with the two forms, reusing `gh_prefix_problem` and the flag-once logic; deny by default.
- [x] `.agents/roles/pf-agt-git.md`, then `scripts/sync-agents.py` and a second clean run.
- [x] `runtime-boundaries.md`, `hardening-status.md` (new item), the orchestrator role, the root `AGENTS.md`, the `IMP-054` contract amendment.
- [x] Hook suite passes on the new tree; `check_docs.py --strict` clean.

## Step 3: review gates

- [x] `pf-agt-diff-reviewer` and `pf-agt-sec-reviewer` on the diff (2026-12-24): diff review CHANGES NEEDED (no High; three findings fixed: stale adapter description in `.claude/agents/pf-agt-git.md`, item 13 placed above the residuals of item 12, a missing comma); security review CLEAR (no finding; hardening notes applied: item 13 residuals and the item 12 sentence updated, tests for a `#` tail and a NUL added).
- [x] Recommendation gates (`pf-agt-product-owner`, `pf-agt-tech-lead`) before the brief's `Approved:` line; the owner records approvals. Done 2026-12-23.

## Step 4: publish and release [OP]

- [x] The owner committed and published the `pf-base` pull request (guard files; PR 160, merged 2026-12-24) and restarted sessions.
- [x] Live probe through `pf-agt-git` (criteria 9, 11, 13; see Live probe below). Hook suite on the reverted tree: done (Evidence). Still open: record the permission mode (auto) in `hardening-status.md` in `pf-base`.
- [x] Records pull requests through `pf-agt-git`: `pf-improvements` PRs 229 and 230 merged; `pf-base` hardening-status PR open as draft; closure records in the PR that carries this line.
- Rollback: revert the `pf-base` pull request; the suite must pass on the reverted tree.

## Evidence (2026-12-24, main session)

- Hook suite on the tree with the change: 1460 passed (1403 before plus 57 new tests). Hook suite on the reverted tree (a copy of `816847b`, the `pf-base` tree before this change): 1403 passed, so the rollback is checked by a run. Both with `pytest` 8 in a temporary virtual environment.
- The new tests were red before the guard change: 9 failed (the accept cases) and the refusal cases passed because the guard denied everything; after it, 190 in `test_git_guard.py` pass.
- `check_docs.py --strict`: 0 findings; `sync-agents.py` run twice clean.

## Live probe (2026-12-24, after PR 160 and the session restart)

Run through `pf-agt-git` in an auto-mode session on the owner's "si" to a proposal naming each operation; the Project was read back by the main session (`gh project item-list`, read-only). A temporary Issue (`pf-base` #161) was created for it.

- Criterion 9: met. `item-add` of the new Issue returned item `PVTI_lADOEgpj5M4BmvyQzhUkPRs`; `item-edit` of `Queue rank` to 999 was accepted; the read-back shows the item with rank 999. Project total 74 to 75.
- Criterion 11: met. A second `item-add` of the same Issue URL returned the same item id; no duplicate.
- Criterion 13: NOT rejected. `item-add` with `/issues/160`, a pull-request number, was accepted by the guard and GitHub created a `PullRequest` item (`PVTI_lADOEgpj5M4BmvyQzhUkQbE`, rank null). The guard cannot tell an Issue number from a pull-request number in the URL. Total 75 to 76. Consequence: a PR-number URL leaves a stray item that only the owner can delete (no delete form is allowed). The owner decides whether to accept this as a documented limit or to open a follow-up to check the target.
- Exit codes of the second and third `item-add` were inferred as 0 (the tool did not show them); the outputs and the read-back are the evidence.
- Cleanup: the owner deleted Issue #161 (its item left the Project, total back to 75). The owner then deleted the stray PR #160 item; the main session read the Project back: no `PullRequest` item for #160 (total 75, the count includes one item added meanwhile by the Project).

## Change log

- 2026-12-22: registered on the owner's approval in the conversation (the durable option). Issue #152 holds the item.
- 2026-12-23: product and technical gates returned (approved with conditions); step 0 run by the main session; Amendment 1 recorded and the owner approved the brief (conversation); not started.
- 2026-12-24: the owner ordered "Trabajemos con IMP-065, muevela a In Progress. Y empieza."; Status set to In Progress through `pf-agt-git` and read back (rank 11 unchanged). Steps 1 to 3 done in the `pf-base` working tree (guard `gh_project_problem` table, tests, docs, adapter description) and the `IMP-054` contract third amendment; nothing committed. Next: the owner's order to branch, commit, push and open the `pf-base` pull request, then the live probe (criteria 9, 11, 13).
- 2026-12-24: `pf-base` PR 160 and `pf-improvements` PR 229 merged; sessions restarted; live probe run (see Live probe): criteria 9 and 11 met, criterion 13 accepted a pull-request number and left a stray item. Open for the owner: delete the stray PR #160 item; decide the criterion 13 outcome (accept the limit or follow-up); record the permission mode in `hardening-status.md`; then acceptance gates and release (Project Status, Issue 152, roadmap, backlog).
- 2026-12-24: criterion 13 outcome (owner, conversation): accept the limit now and open a follow-up so the guard checks the number is an Issue: `IMP-070` (Issue #162, brief drafted, intake gates pending). Until it ships the main session confirms an `item-add` or rank target is an Issue before briefing `pf-agt-git`. The stray PR #160 item was deleted by the owner's authorization and read back.
- 2026-12-24: acceptance gates. `pf-agt-product-owner`: ACCEPT WITH CONDITIONS (follow-up opened and registered; limit recorded in the change log and hardening status; stray item deleted; permission mode recorded; Project, Issue, roadmap and backlog kept in agreement). `pf-agt-tech-lead`: ACCEPT WITH CONDITIONS (blocking: stray item deleted and read back, follow-up registered and linked from brief, plan and hardening status item 13, hardening-status wording fixed and published; not blocking: read-before rule, token and Code Puppy follow-ups). Not probed: whether the rank form can rank a pull-request item (inferred). Not seen: a documentation-links check result on the records PR.
- 2026-12-24: released by the owner's order ("Avanza con esto"): Project Status set to Released through `pf-agt-git` for Issue #152 (see the Project; it owns the Status). Link from hardening status item 13 to `IMP-070` is still to add in the open `pf-base` PR.
- 2026-12-28: Amendment 2 of the brief reverses item 6 "no read form" and replaces owner-only publishing of guard files with owner-confirmed publishing by `pf-agt-git` for `.claude/`, `.agents/` and guard files; `.github/`, `.githooks/`, `scripts/quality/`, `Makefile`, `*.mk`, `.gitmodules`, `.pre-commit-config.yaml` and `.gitattributes` stay owner-only.
