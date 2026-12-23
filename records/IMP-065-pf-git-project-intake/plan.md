# Plan: `pf-agt-git` adds an Issue to the Project and sets its Queue rank

Date: 2026-12-22

Status: registered 2026-12-22; not started

Level: L

Scope: Ordered steps for the two fixed forms of `brief.md`, reusing the structure of `IMP-062`. Steps labeled [OP] are run by the owner or by the main session on the owner's explicit order.

Related artifacts: `brief.md` (criteria 1 to 10); `records/IMP-062-pf-git-project-status/plan.md`.

## Dependencies

- After `IMP-062` (released).
- Never in parallel with `IMP-059`, `IMP-063` slice 1 or `IMP-064` on the same `pf-base` files.

## Step 0: tool facts [OP]

- [ ] Main session, read-only: `gh version`, `gh project field-list 1 --owner mrturo-pf` (name and type of `Queue rank`, existing values), `gh project item-add --help`, `gh project item-edit --help`; paste them here.
- [ ] Confirm that `item-edit` selects an item by issue URL for a number field, and what `gh` does for an Issue not in Project 1 (it must fail, not add the item).
- [ ] Confirm that `item-add` accepts `--url` (help output pasted) and what it does when the Issue is already an item of Project 1 (it must not create a duplicate item); run by the owner or by the main session on the owner's order against a real Issue, with item counts before and after recorded, no secrets.
- [ ] Fix the rank range and the flag set; record them in the brief by dated amendment if they differ.

## Step 1: tests first (`pf-base`)

In `.claude/hooks/tests/test_git_guard.py` (a guard path: written by the main session or the owner), red before the guard changes:

- [ ] Accepted: each form, with and without the `unset ... &&` prefix; the `ask` text shows the URL and the rank.
- [ ] Refused, one test each: every other `gh project` verb, every flag outside the allowlist, `=` spellings, repeated and missing flags, project number other than `1`, owner other than `mrturo-pf`, a repository other than `pf-base`, a field other than `Queue rank` with `--number`, and the URL shapes of `IMP-062` condition 6.
- [ ] Rank: zero, negative, decimal, empty, leading zero, over range, non-numeric, quoted oddities.
- [ ] Redirection and other shell operators; existing `IMP-062`, `IMP-058`, `gh pr` and `gh run list` tests unchanged and passing.

## Step 2: guard and role text [OP]

- [ ] `git_guard.py`: extend `gh_project_problem` with the two forms, reusing `gh_prefix_problem` and the flag-once logic; deny by default.
- [ ] `.agents/roles/pf-agt-git.md`, then `scripts/sync-agents.py` and a second clean run.
- [ ] `runtime-boundaries.md`, `hardening-status.md` (new item), the orchestrator role, the root `AGENTS.md`, the `IMP-054` contract amendment.
- [ ] Hook suite passes on the new tree; `check_docs.py --strict` clean.

## Step 3: review gates

- [ ] `pf-agt-diff-reviewer` and `pf-agt-sec-reviewer` on the diff.
- [ ] Recommendation gates (`pf-agt-product-owner`, `pf-agt-tech-lead`) before the brief's `Approved:` line; the owner records approvals.

## Step 4: publish and release [OP]

- [ ] The owner commits and publishes the `pf-base` pull request (guard files); restart sessions.
- [ ] Live probe through `pf-agt-git` (criterion 9); record the permission mode in `hardening-status.md`; hook suite on the reverted tree.
- [ ] Records pull request through `pf-agt-git`: change log, `improvements.json`, generated files.
- Rollback: revert the `pf-base` pull request; the suite must pass on the reverted tree.

## Change log

- 2026-12-22: registered on the owner's approval in the conversation (the durable option). Issue #152 holds the item.
