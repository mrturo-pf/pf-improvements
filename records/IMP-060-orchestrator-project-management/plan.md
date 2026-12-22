# Plan: orchestrator project-management duties

Date: 2026-12-20

Status: released 2026-12-22 (reduced cut; accepted by the owner); follow-ups tracked in Issue #138

Level: L (confirmed)

Scope: Ordered slices to add the six project-management duties of the cut (1, 2, 3, 5, 6, one-line 7) to the `pf-orchestrator` role and to `workflow.md`.

Related artifacts: `brief.md`; `records/IMP-055-cloud-operator-agent/brief.md`

Approved: 2026-12-20 by the owner (conversation); acceptance and release approved 2026-12-22 by the owner (conversation)

## Dependencies

- Blocked by: `IMP-055` slice 1a released or closed (satisfied: closed 2026-12-21, with owner waivers) (same role file, adapters and `sync-agents.py`; the release checklist labels its allowlist).
- Never in parallel with `IMP-055`, `IMP-058` or `IMP-059`. Owner order: after `IMP-055`, before `IMP-059`; it does not run first if `IMP-055` stalls.
- Blocks: none.

## Slices

### Slice 1: the role (`pf-base`)

- [x] Add one rule per duty of the cut to `.agents/roles/pf-orchestrator.md`: trigger, output format, recording place. Keep tools and permissions unchanged.
- [x] [OP] The owner regenerates the adapters with `python3 scripts/sync-agents.py` (they are guard files); a second run is clean.
- [x] Hook suite passes, including `test_agents_hook_drift.py`.
- [x] `pf-reviewer` and `pf-security-reviewer` on the diff.

### Slice 2: the lifecycle (`pf-improvements`)

- [x] `workflow.md`: the release coordination checklist (migrate, deploy, verify, rollback) with the executor of each step, labels as capability and not authorization; the one-line retrospective owner and trigger in Step 6. The role is referenced, not restated.
- [x] Both validation commands pass.

### Slice 3: dry runs and acceptance

- [x] Sanitized dry runs in the change log: one checkpoint (real open item), scope-change control (real past decision plus an out-of-scope case), the release checklist (a real past multi-repository release); each states it shows usability only.
- [x] Acceptance gates (`pf-tech-lead`, then `pf-product-owner`), then the owner closes.

## Validation checklist

- [x] Acceptance criteria 1 to 7 of the brief checked.
- [x] No register of state was added.
- [x] Documentation links and language checks pass.

## Change log

- 2026-12-20: intake draft from the owner's review of `pf-orchestrator.md` against project-management duties. Rank placed by the owner: after `IMP-055`, before `IMP-059`.
- 2026-12-20: intake gates returned. Product: APPROVED WITH CONDITIONS (reduced cut 1, 2, 3, 5, 6, one-line 7; defer 4, 8, 9). Technical: APPROVED WITH CONDITIONS, Level L confirmed, agrees with the cut; conditions 1 to 5 added to the brief constraints, criteria rewritten (6), question 3 dropped. The follow-ups are listed in the brief ("Still open").
- 2026-12-20: the owner approved the item for the reduced cut (1, 2, 3, 5, 6, one-line 7; 4, 8, 9 deferred) and fixed the order after `IMP-055`, before `IMP-059`. Slices rewritten to the cut. Roadmap row 3e and the `IMP-059` rank text corrected.
- 2026-12-22: slices 1 and 2 drafted (role section "Project-management duties (IMP-060)" in `pf-base`; "Release coordination" and the retrospective paragraph in `workflow.md`). `pf-reviewer` returned READY and `pf-security-reviewer` returned CLEAR on the uncommitted diff; two Low findings applied (smoke tests are not a read-agent step; the `pf-base` path named). `sync-agents.py` exit 0 with no adapter diff, hook suite 1283 passed, `validate-improvements.py` passed (71). Not committed.
- 2026-12-22: dry runs (slice 3, criterion 5). Each shows that the text is usable on real material; none shows that the orchestrator will follow it. Sources are the `IMP-056` record; nothing outside it was read.
  - Checkpoint over a real open item (`IMP-056`). As of 2026-12-22. Done: released and accepted by the owner 2026-12-18 (plan change log, "Final acceptance"); protected-test edits `2a7c6a9` and `bb0571c` approved by the owner 2026-12-18 (change log, "Protected tests"); the 2026-12-17 live read-only checks of IAM, revision limits, Workload Identity condition and branch protection (change log); the controlled run and negative cases: unverified, blocked until the export backfill reaches December. Waiting on the owner: the open decisions on the `[critical]` subject, the empty service scope and the Dockerfile lockfile and digest. Due: 2026-12-25 onward, the 7-day cost (criterion 11, upper bound shared with other Cloud Run services; reminder already created); 2026-12-23, the `pf-svc-user` Trivy ignore entry. Next action: after 2026-12-25 record the cost and close. Reminder proposals: none new (both dates already have one or are the owner's). Usable: every item carries its evidence or "unverified"; no rank, priority or live owner field was needed. Gap found: the checkpoint has no place for "blocked by an external dataset"; it fits in "unverified" with the reason.
  - Scope-change control, real past case: after the first owner approval of `IMP-056`, the protected tests `tests/contract/` and `tests/acceptance/` were edited beyond the one rename approved (found by review; the owner confirmed on 2026-12-18). Under the rule this is a change after the freeze touching protected tests, so the orchestrator stops, reports it to the owner, drafts the log line, and does not continue until the owner answers; here that is what the record shows happened, so the text matches the real outcome. Out-of-scope case that stops and drafts (hypothetical, labeled): a `pf-coder` brief allows only `pf-ops-billing`, and the diff also changes a shared deploy workflow in `pf-svc-common`. A file outside the allowed list is always an amendment: the orchestrator stops, reports the file and the reason, drafts the amendment for the owner, and sends no further step. Usable: the stop conditions are decidable from `git diff --stat` and the brief's file list.
  - Release checklist over a real multi-repository release (`IMP-056`, 2026-12-17). Step 1 go/no-go: reviewers and gates returned with conditions settled (change log). Step 2 migrate: not applicable (no database). Step 3 publish: service PRs 4 to 7 in `pf-ops-billing`, shared workflow PRs 84 to 86 in `pf-svc-common`, proxy PR 51, runner PR 17, each by `pf-git` on the owner's command. Step 4 deploy: first deploy, route map applied with the `IMP-043` procedure, `BILLING_URL` set and the proxy redeployed, manual approvals by the owner; the Scheduler runs were manual and by the owner (the `IMP-055` operator agent did not exist yet). Step 5 verify: smoke test and the first real runs (run 1 failed with 503, run 2 sent the report); reads by the owner through Cloud Shell (`IMP-053` was not yet in use). Step 6 rollback: the plan names it (remove the runner endpoint). Usable: all six steps map to what happened; gap found: the real order was service, gateway, proxy, grant, runner, so a checklist for a new service should say the owner fixes the repository order in step 1 and records it. Not applied to the text: one release does not justify a longer checklist.
- 2026-12-22: technical acceptance gate (pf-tech-lead): APPROVED WITH CONDITIONS. Criteria 1, 4 and 5 verified on the diff (role :317-347, workflow.md Release coordination and Step 6, dry runs spot-checked against the IMP-056 plan); 3 and 6 met on the reviewer summaries and an append-only plan diff; 2 and 7 re-run on the final tree by the assistant: sync-agents.py clean with no adapter diff, validate-improvements.py with --write-generated no generated diff and plain validation passed (71), hook suite 1283 passed, check_docs.py 0 findings in both repositories, check-language.py passed (304 files). Blocking left: commits and PRs by pf-git on the owner's command with required CI checks passing and run IDs recorded before released or closed. Follow-ups: repository order in checklist step 1, revisited at the next multi-repository release; the recording place of scope-change control for routine work and a "no addition" retrospective outcome; the brief's "Still open" items (owner).
- 2026-12-22: product acceptance gate (pf-product-owner): APPROVED WITH CONDITIONS. The delivered text meets the brief's acceptance criteria and the approved reduced cut (duties 1, 2, 3, 5, 6 and the one-line 7), with no scope creep and no register of state. The dry runs are sufficient as usability evidence only. Relied on the technical gate. Open: commit and PRs by pf-git on the owner's command with green CI and run IDs. Follow-ups, each needing an owner and a date, tracked in Issue #138 and not in a new register: checklist step 1 repository order; recording place for routine-work scope control and a "no addition" retrospective; the brief's three "Still open" items. The owner decides on release or closure and records `Approved:` for acceptance.
- 2026-12-22: published and merged. `pf-base` PR 143 (merge `9745ba7`) and `pf-improvements` PR 189 (merge `311c7ef`), both merged by the owner at 12:31 UTC with all required checks passing (`pf-base`: runs 51057766170, 51057766471, 51057765957; `pf-improvements`: runs 51055596196, 51055597003, 51055596141). `pf-git` could not publish the role file (guard path), so the owner committed, pushed and opened PR 143 from their shell. Blocking condition 3 of the technical gate and condition 1 of the product gate are met.
- 2026-12-22: acceptance and release. The owner (conversation, "Pasa a Released y registra approved") approved the release of the reduced cut. Status `released`. Follow-ups, all open and tracked in Issue #138, not in a register: the repository order in checklist step 1 (revisit at the next multi-repository release); where scope-change control records its output for routine work and that the retrospective may conclude "no addition"; whether the private-memory checkpoints are retired; whether `.agents/roles/pf-orchestrator.md` becomes a guard file (`pf-git` cannot publish it today, the owner does); the `IMP-059` one-position delay. The owner agreed to track them; none is decided. Not verified: that the orchestrator follows the text in a live session (the dry runs show usability only); criterion 5 rests on `IMP-056` only.
