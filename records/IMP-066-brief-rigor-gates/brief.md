# Brief: brief-rigor gates (no open questions at the decision gate, EARS criteria with verify commands, pre-mortem)

Date: 2026-12-22

Status: registered 2026-12-22; owner approved the registration in the conversation; Issue [#153](https://github.com/mrturo-pf/pf-base/issues/153); brief approved 2026-12-22; Amendment 1 approved 2026-12-23; not started

Level: M (role text only; no hook, guard, adapter or code)

Scope: Add three practices to the PF agent roles as PF-written text: (1) Gate A: a Level M or L brief leaves the decision gate with zero `[NEEDS CLARIFICATION]` markers; (2) acceptance criteria in the form "WHEN <trigger> THE SYSTEM SHALL <observable response>" plus a verify command; (3) a pre-mortem by `pf-agt-architect` whenever it runs at intake. Nothing else changes.

Related artifacts (the one allowed-file list, same in the plan): `.agents/roles/pf-agt-planner.md`, `pf-agt-product-owner.md`, `pf-agt-tech-lead.md`, `pf-agt-architect.md`, `pf-agt-diff-reviewer.md`. Not edited: the orchestrator role, `change-levels.md`, `improvements/workflow.md`, `sync-agents.py`, any hook or adapter. Upstream ideas (read, not copied): `the-architect` (Gate A, Gate B, EARS, `blueprint-validator`) and `gstack` (`spec`).

Product-review: approved with conditions (pf-agt-product-owner, 2026-12-22; conditions applied below)

Tech-review: approved with conditions (pf-agt-tech-lead, 2026-12-22; blocking conditions applied below; follow-ups in the plan)

Architect: not required

Approved: 2026-12-22 by the main session on the owner's conversation order (the owner agreed to approval if the gates passed): both gates passed with conditions, all applied here. Reserved owner decision taken as proposed by the product gate: pilot deadline of 60 days (inferred figure; the owner may change it).

Superseded-by: none

Type: process

## Problem

Briefs state acceptance criteria as prose and can reach implementation with unanswered questions. A `verify` that names a file no step creates, or a decision left implicit, is found only at review or after merge.

## Objectives and acceptance criteria

1. Gate A at the decision gate . `pf-agt-planner` marks every open decision `[NEEDS CLARIFICATION: question]`; markers may stay open during intake. `pf-agt-product-owner` and `pf-agt-tech-lead` do not return an approving verdict on a Level M or L brief while one remains, and each marker closes as an answer, a confirmed default, or an explicit non-objective. The existing user-override path in `pf-agt-orchestrator.md` stays as it is: Gate A is not a second, stricter rule beside it. A marker still open when `pf-agt-diff-reviewer` sees the diff is a High finding (`CHANGES NEEDED`) unless the brief quotes the owner's override. Check: a sample brief with one open marker makes the product owner and the diff reviewer each report it.
2. EARS criteria, scoped to Level M and L briefs. Each criterion has one verify command; a criterion that needs live or owner evidence carries the tag `owner-checked` instead of a command. `pf-agt-diff-reviewer` flags a criterion with neither, and a command that names a file no step creates, as a finding at the severity its role already gives to a missing check; it does not block the intake gates. The orchestrator already copies the product owner's intake proposal into the brief; the criteria are not reworded. Check: a sample brief with one criterion lacking a command is flagged.
3. Verify-command rules, written into the role text : local and read-only, or the repository's documented test commands runnable under the tester and coder hooks; never `gh`, `gcloud`, `psql`, network, deploy or production; each can fail (it fails before the change wherever feasible); reviewers read the commands and never run them.
4. Pre-mortem . When `pf-agt-architect` runs at intake (a Level L change that adds a service, changes a cross-repository contract or moves ownership), it also runs a short pre-mortem: false premises, cost, execution, the blind spot. Findings that survive their own rebuttal become risks or non-objectives; one that invalidates the design returns it to `pf-agt-planner`. No orchestrator edit.
5. Existing briefs and approved records are not rewritten; the rules apply from the next intake.
6. Validation: hook suite, `check_docs.py --strict`, a second `sync-agents.py` run clean (`git status --porcelain .claude/agents .wibey/agents` empty); `pf-agt-diff-reviewer` on the diff.
7. Pilot, with a deadline: apply the rules to the next Level M and the next Level L intake after this one (`IMP-066` itself does not count) and record in the plan whether each practice caught something, judged per practice. If no Level L intake occurs within 60 days after release, the pilot closes on the Level M result alone and the pre-mortem is marked "unproven"; the record stays open until then. A practice that caught nothing is proposed for removal. Release does not wait for the pilot.

## Non-objectives

- No new agent, command, hook, guard rule or CI check; no `[NEEDS CLARIFICATION]` tooling beyond text.
- No copied upstream text; no change to who approves: the owner records `Approved:`.

## Cut-line

If any step needs a guard file (`GUARD_FILES`, `sync-agents.py`, a hook, `.claude/agents/*`), the orchestrator role, or more than text edits to the five roles, stop and open a new intake. Do not widen this one.

## Affected repositories

`pf-base` (the five role files; `pf-agt-coder` can edit them with Edit and Write, but `pf-agt-git` cannot stage anything under `.agents/`, so the owner or the main session on the owner's order commits and publishes the pull request) and `pf-improvements` (records).

## Dependencies and order

- Never in parallel with `IMP-059`, `IMP-060` follow-ups or `IMP-063` slice 1 on the same role files; can run in parallel with `IMP-064` and `IMP-065`.
- Rollback: revert the `pf-base` pull request; adapters are thin pointers, so nothing needs regenerating.
- Cost: none. Effort about 0.5 d (inferred).

## Queue

Position `3g6` in `portfolio-roadmap.md`, directly after `IMP-065` (`3g5`) and before `IMP-059`; Project `Queue rank` 12. `IMP-059` and every later item shifted down by two together with `IMP-067`. The Project owns the numbers and wins on a difference.

## Amendment 1 (approved 2026-12-23)

Source: owner order (conversation, 2026-12-23) after reading `Decepticon` (`docs/QUALITY_BAR.md`, `CONTRIBUTING_AGENT.md`, the `Invariant | Enforcement` tables of its `AGENTS.md`). Ideas are read, not copied: all text is PF-written, no upstream file is vendored. Product-review and tech-review: approved with conditions (2026-12-23; applied). Approved: Amendment 1 approved 2026-12-23 by the owner's conversation order ("run the intake and, if everything is OK, treat the amendments as approved"); both gates returned approved with conditions, all applied above. Reserved decisions taken as proposed: the slop checklist lives in the reviewer role only, not in `pf-agt-coder`. Allowed-file list unchanged (the same five roles); no new file, hook, guard or adapter.

8. Slop signatures in `pf-agt-diff-reviewer`. The role gains a short PF-written checklist (at most about 25 lines) of tells that a diff is padded or drive-by: a comment that restates the next line; a docstring that restates its parameters; a helper called from one place; a speculative option or `**kwargs` nobody uses; a defensive `try/except` that only logs and re-raises; a wrapper that adds nothing; a section banner in a one-screen module; flag words ("leverage", "robust", "comprehensive"). The checklist lives in the role text only; the reviewer reads the diff and runs nothing. A tell is a Low finding (`.agents/roles/pf-agt-diff-reviewer.md` defines High, Medium and Low only), never a blocker by itself, at most three slop findings per review, grouped; it is raised only against lines the diff adds, never against pre-existing text. Flag words count only when the diff adds them. The checklist is the documented repository rule that the role's "Skip style preferences unless they break a documented repository rule" (`.agents/roles/pf-agt-diff-reviewer.md:68`) refers to; no pointer to `verification-discipline.md`. Each slop finding still passes the role's four-part proof (`path:line`, trigger, surrounding code read, defensible severity); a tell that fails it goes under "Inferred". Check: a sample diff with two planted tells makes the reviewer report both; a clean diff gets none.
9. Surgical-diff rule in `pf-agt-diff-reviewer`. A changed hunk inside an allowed file that traces to no objective or criterion of the brief is reported as scope drift (Low; Medium if it changes behavior). Hunks outside the list stay under check 1 of the role (the role already requires the allowed-file list and stops without it, `.agents/roles/pf-agt-diff-reviewer.md` line 10); adjacent cleanups are mentioned as follow-ups, never required. Check: a sample diff with one untraced hunk is flagged once.
10. Criteria layout. For a brief with more than three criteria, `pf-agt-planner` may present each criterion as a two-column table row `Criterion | Verify` (the verify command or `owner-checked`), the layout of criterion 2 made scannable. Optional wording, no new rule beyond criterion 2.
11. Pilot (criterion 7) also records, per practice, whether criteria 8 and 9 caught something and whether they produced false positives (a false positive is a finding the owner or the author rejects with a reason, recorded in the plan change log); a practice with only false positives is proposed for removal.

Reserved owner decision: whether the slop checklist lives in the diff-reviewer role only (proposed) or also in `pf-agt-coder`, so the author sees the tells before review. Proposed: reviewer only; a second copy is a new intake.

Non-objectives added: no copied upstream catalog; no ban on AI co-author trailers (Decepticon's rule conflicts with the attribution the sessions here use; not adopted); no change to `pf-agt-tester`.
