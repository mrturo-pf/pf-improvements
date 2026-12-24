# Brief: orchestrator project-management duties

Date: 2026-12-20

Status: released 2026-12-22 (reduced cut, accepted by the owner; see the plan change log); Issue #138 tracks the follow-ups

Level: L (confirmed by the technical gate, 2026-12-20: two repositories, and agent configuration runs `pf-security-reviewer`)

Scope: Define, in the `pf-orchestrator` role and in `workflow.md`, the project-management duties that no role owns today and that the orchestrator can fulfil with the sources it can read: checkpoint, follow-up tracking, proactive reminder proposals, scope-change control, release coordination, and the owner and trigger of the retrospective. The status view, backlog maintenance and the dependency and risk watch are deferred.

Related artifacts: `.agents/roles/pf-orchestrator.md` (`pf-base`); `records/IMP-055-cloud-operator-agent/brief.md` (the cloud operator agent whose allowlist labels the delegable release steps); `records/IMP-053-cloud-read-agent/brief.md` (post-state verification); `portfolio-roadmap.md`; `workflow.md`

Product-review: approved with conditions (pf-product-owner, 2026-12-20; conditions applied)

Tech-review: approved with conditions (pf-tech-lead, 2026-12-20; blocking conditions applied, the rest are follow-ups below)

Approved: 2026-12-20 by the owner (conversation), release approved 2026-12-22 (conversation), for the reduced cut below, which the assistant proposed and the owner approved in the same reply

Superseded-by: none

Type: process

## Objective

`pf-orchestrator` carries one request from intake to acceptance inside a session. Nobody owns what happens between sessions and between improvements. Today that work lives in the assistant's private memory (checkpoints for `IMP-029`, `IMP-053`, `IMP-054`) or in the owner's head. Make it a stated duty of the orchestrator for the duties in the cut, produced as drafts the owner records, with no new agent, no new tool, and no new place to store task state.

## Gap list (from the 2026-12-20 review of `pf-orchestrator.md`)

| # | Duty | State today |
| --- | --- | --- |
| 1 | Checkpoint at the end of a unit of work | Not defined; subagents never see the conversation and the orchestrator leaves no state |
| 2 | Follow-up and condition tracking after release | Partial: "a follow-up needs an owner"; nobody watches it close |
| 3 | Proactive reminders | Partial: created only when the owner asks or approves a proposal; no trigger for proposing one |
| 4 (deferred) | Portfolio status view | Not defined; the end-of-run report is per request |
| 5 | Scope-change control in flight | Partial: rank is rechecked only at the recommendation gate; `pf-coder`'s "unrequested decisions" have no rule |
| 6 | Release coordination | Partial: acceptance gates exist and the deploy order is in the root `AGENTS.md`; no go/no-go checklist that sequences migrate, deploy, verify, rollback |
| 7 | Retrospective and measures | Not defined; `docs/agents/verification-discipline.md` has no owner or trigger for adding to it |
| 8 (deferred) | Backlog maintenance | Intake only; no review of stale items or rank |
| 9 (deferred) | Dependency and risk watch across improvements | Dependencies are proposed at intake and never watched |

## Non-objectives

- No new agent, no new tool, and no new permission for any agent. The orchestrator keeps no `Edit` or `Write` and no `gh`: every output is a draft the owner records.
- No new Markdown register of status, rank, priority, owners, risks or follow-ups in `pf-improvements` (its README and `AGENTS.md` forbid it). The status view and the watches are derived on request from `generated/agent-context.md`, the artifacts and the plan change logs.
- No time-based automation: there is no scheduler for the orchestrator, so every duty is triggered by an event (a gate, a release, a pause, a request), never by a calendar.
- No execution of cloud operations. Release coordination produces a checklist; each step names who runs it (see item 6 below).
- No change to the approval rules: the owner still records every approval and every gate.
- Deferred, with the reason (2026-12-20 gates): the status view (4), backlog maintenance (8) and the dependency and risk watch (9). The Project owns that state, the orchestrator cannot read it (its `gh` is blocked) and `generated/agent-context.md` does not carry status, so these would be stale derived copies. Revisit after the first cut shows whether the checkpoints cover the need; if later built, each must state its source and freshness limit and stay derived, with no register.
- No measures that need a source the orchestrator lacks (tokens, cost).

## Affected repositories

`pf-base` (`.agents/roles/pf-orchestrator.md`, the generated adapters, `docs/agents/`), `pf-improvements` (`workflow.md`, `portfolio-roadmap.md` maintenance rule).

## Scope

In the cut:

1. **Checkpoint.** At the close of a gate, a slice, an acceptance, or a pause, and on request, the orchestrator drafts a sanitized checkpoint: done (each item with its evidence or "unverified"), waiting on the owner, due dates, next action. For an improvement it is a dated "as of" entry appended to the plan's change log; for routine work it stays in the reply. It cannot detect the end of a session, so the trigger is the events above, not the session end.
2. **Follow-up tracking.** The checkpoint lists every open condition and follow-up with its owner and date (the end-of-run report already lists open conditions; this adds the re-listing and the date); a related gate or a request re-lists the ones still open.
3. **Proactive reminders.** Every condition with a date and every decision waiting on the owner produces a reminder proposal. The existing reminders rule is not restated and does not change.
5. **Scope-change control.** Any `pf-coder` "unrequested decision", and any brief change after the freeze, is reported to the owner and logged, and fails closed (see Constraints); the rank and roadmap position are rechecked when the level or scope moves.
6. **Release coordination.** A go/no-go checklist in `workflow.md` that sequences migrate, deploy, verify, and rollback across repositories, with each step labeled by who runs it: the owner; `pf-git` for the publish steps; the `IMP-055` operator agent only for what its released allowlist covers (slice 1a is Scheduler pause, resume and `RunJob`; Cloud Run deploys are slice 1b, unranked; applying migrations, manual deployment approval and cancelling runs stay with the owner); the `IMP-053` read agent for post-state verification. The checklist works without `IMP-055`; `IMP-055` only changes which steps the owner can delegate.
7. **Retrospective (one line).** `workflow.md` Step 6 names who proposes additions to `docs/agents/verification-discipline.md` and when (at acceptance, drafted for the owner). Removing or rewording an existing item stays an owner decision.

## Constraints

- Public repository: no credentials, account identifiers or personal data in any artifact or example.
- Guard files are edited only at the owner's order; if the generated adapters under `.claude/` are blocked for `pf-coder`, the owner runs `python3 scripts/sync-agents.py`.
- Never in parallel with `IMP-055` slice 1a, `IMP-059` or `IMP-058`: same role file, adapters and `sync-agents.py`.
- Each duty states its trigger, its output format and where the owner records it; a duty without all three is not done.
- Conditions of the technical gate (blocking): (1) a checkpoint is a dated "as of" entry appended to the plan change log, never edited in place, with no rank, priority or live owner field; routine-work checkpoints stay in the reply only; the Project wins on any difference. (2) Scope-change control fails closed: the orchestrator may stop on its own but never continues on its own; every unrequested decision is reported and logged; when unsure it is out of scope; a file outside the allowed list, a contract, schema or Level L trigger, a security-trigger match, an open reviewer finding, or any change after the brief freeze is always a drafted amendment for the owner. (3) The reminders rule (`pf-orchestrator.md`, "Reminders") is kept in substance: creation only on an ask or an approval, Google Calendar only, otherwise the task text and date; the new duty only adds when to propose. (4) The release checklist points to the `pf-db` `AGENTS.md` for how migrations are applied and to the root pre-push rule instead of restating them, and labels `IMP-053` verification "while the owner holds a valid token; Cloud Shell otherwise". (5) Each checkpoint "done" item cites its evidence (PR, run ID, change-log entry) or says unverified, and is sanitized.

## Acceptance criteria

"The cut" means the set of duties the owner records at approval.

1. `pf-orchestrator.md` has one rule for each duty in the cut, each with trigger, output format and recording place, and each references existing text (reminders rule, Step 6, open conditions) instead of restating it. `.agents/catalog.yaml` (orchestrator entry) and the adapter frontmatter are unchanged in `git diff`, and the roster description row matches the role.
2. `python3 scripts/sync-agents.py` exits 0 and a second run leaves `git status` clean [OP, the owner runs it: the generated adapters are guard files]; the hook suite passes (`uv run --no-project --with pytest python -m pytest -q .claude/hooks/tests`), including `test_agents_hook_drift.py`.
3. `pf-reviewer` confirms on the diff that no register was added: no status, rank, priority, owner or risk state is stored or edited in place, and each checkpoint is a dated "as of" entry appended to a plan change log. `python3 scripts/validate-improvements.py` also passes (it does not prove this by itself).
4. `workflow.md` holds the release checklist and the retrospective owner and trigger. Every step names who runs it; the labels describe capability, not authorization; applying migrations, manual deployment approval and cancelling runs are marked as the owner's; `IMP-055` steps match its allowlist as released, not as planned.
5. Sanitized dry runs recorded in the plan's change log, each stating that it shows the text is usable and not that the orchestrator will follow it: one checkpoint over a real open item; scope-change control over a real past unrequested decision plus one out-of-scope case that stops and drafts; the release checklist over a real past multi-repository release (for example `IMP-056` or `IMP-052`).
6. `pf-reviewer` and `pf-security-reviewer` (agent configuration trigger) return no unresolved High finding on the diff.
7. Documentation links and language checks pass in both repositories.

## Cost

$0 infrastructure; effort about 0.5 to 1 day across both repositories for the reduced cut (inferred). Cheaper alternative considered: keep the checkpoints in the assistant's private memory (the current state); it is not durable, depends on one tool and cannot be reviewed. The reduced cut is the smaller alternative the owner approved.

## Order

Owner order of 2026-12-20: after `IMP-055`, before `IMP-059`. By the roadmap notes `IMP-055` holds Project `Queue rank` 6 and `IMP-059` holds 7, so this item takes 7 and `IMP-059` moves to 8 (the Project holds the numbers and the owner sets them). Owner decision of 2026-12-20: the order is fixed (after `IMP-055`, before `IMP-059`) and does not move ahead of `IMP-055` if that item stalls. Reason for the placement: it edits the same role file and adapters as `IMP-055`, so it follows it, and the release checklist can then label the `IMP-055` allowlist as it stands.

## Intake review (2026-12-20)

- Product gate: APPROVED WITH CONDITIONS. It recommends the reduced cut: duties 1, 2, 3, 5, 6 and 7 as one line (owner and trigger for `verification-discipline.md` in `workflow.md` Step 6, no measures); defer 4, 8 and 9 because the Project owns that state, the orchestrator cannot read it, and `generated/agent-context.md` does not carry status. Effort of the reduced cut about 0.5 to 1 day (inferred). It asks the owner to check that `IMP-059` is not security or money-correctness work before accepting the delay.
- Technical gate: APPROVED WITH CONDITIONS, Level L confirmed, agrees with the reduced cut. The canonical role is not a guard file (`pf-coder` may edit it); the generated adapters are, so regeneration is [OP]. Its blocking conditions are in "Constraints" and "Acceptance criteria" above. If all nine duties stay, 4, 8 and 9 must state their source and freshness limit and remain derived, with no register.
- The owner originally asked for all nine duties and then approved the reduced cut on the assistant's proposal (2026-12-20); the three deferred duties can be reopened as a new item.

## Owner decisions (2026-12-20)

1. The cut: the reduced cut (duties 1, 2, 3, 5, 6 and the one-line 7); 4, 8 and 9 deferred.
2. Approved and recorded in this brief; the owner sets the Project `Queue rank`.
3. The Issue is created on the owner's command, then the manifest and the index entries.
4. Order fixed: after `IMP-055`, before `IMP-059`; it does not run first if `IMP-055` stalls.
5. Roadmap row 3e (Scheduler only) and the `IMP-059` rank text corrected in the same change.

## Still open (follow-ups, owner)

- Whether private-memory checkpoints are retired once checkpoints live in plan change logs.
- Whether to guard `.agents/roles/pf-orchestrator.md` as a guard file (a separate item; today only the `.agents/**` security trigger covers it).
- `IMP-059`: its own brief types it `security`. The owner agreed to the placement of `IMP-060` ahead of it on 2026-12-20; the delay is one queue position (about 0.5 to 1 day of effort, inferred). Reorder if that is not acceptable.
