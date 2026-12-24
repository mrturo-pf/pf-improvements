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
- [ ] `item-add` with an `/issues/N` URL whose N is a pull-request number (owner decision 2026-12-23: probe it live): not run. It adds a stray item that the owner deletes, so it waits for the owner's order and for the guard (run through `pf-agt-git` in the live probe).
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

- [ ] The owner commits and publishes the `pf-base` pull request (guard files); restart sessions.
- [ ] Live probe through `pf-agt-git` (criterion 9); record the permission mode in `hardening-status.md`; hook suite on the reverted tree.
- [ ] Records pull request through `pf-agt-git`: change log, `improvements.json`, generated files.
- Rollback: revert the `pf-base` pull request; the suite must pass on the reverted tree.

## Evidence (2026-12-24, main session)

- Hook suite on the tree with the change: 1460 passed (1403 before plus 57 new tests). Hook suite on the reverted tree (a copy of `816847b`, the `pf-base` tree before this change): 1403 passed, so the rollback is checked by a run. Both with `pytest` 8 in a temporary virtual environment.
- The new tests were red before the guard change: 9 failed (the accept cases) and the refusal cases passed because the guard denied everything; after it, 190 in `test_git_guard.py` pass.
- `check_docs.py --strict`: 0 findings; `sync-agents.py` run twice clean.

## Change log

- 2026-12-22: registered on the owner's approval in the conversation (the durable option). Issue #152 holds the item.
- 2026-12-23: product and technical gates returned (approved with conditions); step 0 run by the main session; Amendment 1 recorded and the owner approved the brief (conversation); not started.
- 2026-12-24: the owner ordered "Trabajemos con IMP-065, muevela a In Progress. Y empieza."; Status set to In Progress through `pf-agt-git` and read back (rank 11 unchanged). Steps 1 to 3 done in the `pf-base` working tree (guard `gh_project_problem` table, tests, docs, adapter description) and the `IMP-054` contract third amendment; nothing committed. Next: the owner's order to branch, commit, push and open the `pf-base` pull request, then the live probe (criteria 9, 11, 13).
