# Plan: agent naming (`pf-agt-*`)

Date: 2026-12-21

Status: draft; not started; Amendment 1 of the brief (the operator joins phase 1) approved 2026-12-22 and applied below

Level: L

Scope: Ordered slices to rename the 14 project agents in two phases, with the name map and conditions of `brief.md`. Steps labeled [OP] are run by the owner or the main session, not by `pf-agt-git` (the guard files cannot be staged by it).

Related artifacts: `brief.md` (name map, conditions 1 to 12); `records/IMP-059-code-puppy-enforcement/brief.md`

## Dependencies

- Blocked by: `IMP-060` released or closed (`IMP-055` slice 1a closed 2026-12-21, with owner waivers).
- Never in parallel with `IMP-055`, `IMP-058`, `IMP-059` or `IMP-060`. Owner order: directly after `IMP-060`, before `IMP-059`.
- Blocks: `IMP-059` (it builds Code Puppy enforcement on the final names).

## Slice 0: preparation (`pf-base`)

- [ ] Inventory every occurrence of the 14 old names outside `records/` (`pf-base`, `pf-improvements`, `pf-svc-gateway-proxy` and `pf-db` docs, `.wibey/agents`) and the Code Puppy configuration outside the repository; record who renames each piece. The exclusion list keeps `records/` and, by name, `records/IMP-029-scheduler-workload-authentication/contract.md` line 235 (owner decision, 2026-12-22); `improvements/workflow.md` line 576 is not excluded and is renamed in phase 1.
- [ ] Extend `test_agents_hook_drift.py` first (brief condition 4) and run it red against the current names where it should fail; keep it for both phases.
- [ ] Decide the exclusion list for the "no old name remains" command (brief condition 6) and write the command here.

## Phase 1: prefix only (8 agents)

Agents: orchestrator, architect, product-owner, tech-lead, tester, coder, git, cloud-operator (Amendment 1; no `.wibey/agents` or Code Puppy copy, it is `CLAUDE_ONLY`).

- [ ] Rename the role files in `.agents/roles/` and the adapters in `.claude/agents/` and `.wibey/agents/`; set the frontmatter `name:` to the new name; update `.agents/catalog.yaml` and `.agents/shared/*`.
- [ ] [OP] Guard files: `.claude/hooks/readonly_bash.py` (`OWN_HOOK_AGENTS`, `PF_GIT`, the read-only names), `hook_shell.py` (`GUARD_FILES` regex for `pf-agt-git.md` and `pf-agt-cloud-operator.md`, with a test that both protected paths exist in the real repository and that the old `pf-cloud-operator.md` path no longer exists), `OPERATOR_AGENTS`, `operator_guard.py`, `pf_cloud_operate.py` and the `coder_guard.py` message for the operator, the `CLAUDE_PROBES` key, the role heading, `git_guard.py` messages, `scripts/sync-agents.py` (`EXPECTED`, `CLAUDE_ONLY`, probe keys, the two assertions of brief condition 2), the orchestrator's `Agent(...)` list.
- [ ] No aliases: remove the old names from every hook set; add the unknown-agent test with the old names and the variants `pf-agt-coder-2` and `PF-AGT-CODER` (brief condition 3).
- [ ] Update the tests that cite the names and the docs (`AGENTS.md`, `docs/agents/*`, `scripts/git/ecosystem-git-runbook.md`).
- [ ] [OP] `python3 scripts/sync-agents.py`; a second run is clean; delete old-name `.wibey/agents` files.
- [ ] Code Puppy: rename the in-repo adapters and the configuration located in slice 0.
- [ ] Hook suite and the consistency test pass; guard test per guarded agent (coder, git, tester, cloud-operator) under the new name; the operator test sends the exact wrapper line in `default` mode with the old name and the variants and expects a block, not `ask`, and keeps the `ask` case and the deny-outside-default-mode case under the new name; the roster test asserts that `OPERATOR_AGENTS`, `CLAUDE_ONLY` and the `CLAUDE_PROBES` keys are subsets of `EXPECTED`; record the results in the change log.
- [ ] Review the diff with `pf-reviewer` and `pf-security-reviewer`; both keep their current names until phase 2.
- [ ] Same-phase docs pull requests in `pf-improvements` (links to `.agents/roles/`, and `workflow.md` line 576), `pf-svc-gateway-proxy` and `pf-db`, merged right after; search for `.agents/roles/pf-` URLs (brief condition 7).
- [ ] [OP] Re-pin `wrapper.sha256` for the renamed `pf_cloud_operate.py` right after the phase 1 merge, and again after any rollback (owner decision, option b): until then the wrapper refuses every operation (fails safe).
- [ ] Release phase 1 on its own: owner restarts open sessions; delegation round trip for each of the 8 agents. The operator's round trip, in a normal-mode session: start under the new name, the sandbox probe is rejected, an alias not on the list is refused before asking, and one real Scheduler pause and resume on the owner's confirmation proves the re-pin. Any waiver is written here by the owner; none is recorded.
- Rollback of phase 1: revert the whole `pf-base` pull request (a partial revert can leave `GUARD_FILES` mismatched, which fails open), then the docs pull requests, then re-pin the wrapper; restart open sessions.

## Phase 2: new names (6 agents)

Starts only after phase 1 is merged and accepted. Agents: reviewer to diff-reviewer, security-reviewer to sec-reviewer, domain-reviewer to finance-reviewer, reader to code-explorer, cloud-reader to cloud-auditor, thinker to planner.

- [ ] Same steps as phase 1 for these six (roles, adapters, catalog, hooks `CLOUD_READER` and the read-only names, `sync-agents.py`, tests, docs, module docs, Code Puppy).
- [ ] Guard test for code-explorer and cloud-auditor under the new name; delegation round trip for each of the 6.
- [ ] `pf-agt-diff-reviewer` and `pf-agt-sec-reviewer` on the diff.

## Validation checklist

- [ ] Brief acceptance criteria 1 to 4 checked for each phase.
- [ ] Old-name search returns nothing outside the exclusion list.
- [ ] Both validation commands of `pf-improvements` pass; documentation links and language checks pass.
- [ ] Acceptance gates (`pf-tech-lead`, then `pf-product-owner`) after phase 2; the owner closes.

## Change log

- 2026-12-21: plan drafted from the brief and its twelve intake conditions.
- 2026-12-22: Amendment 1 of the brief drafted (proposed, not approved): `pf-cloud-operator` becomes `pf-agt-cloud-operator` in phase 1, so the roster is 14 agents and phase 1 has eight. If approved, the phase 1 steps below apply to it as well: the `GUARD_FILES` regex covers both guarded role files, the hook sets and `OPERATOR_AGENTS` drop the old name, a guard test for the operator under the new name, no `.wibey/agents` or Code Puppy piece. Until the owner approves, nothing here changes.
- 2026-12-22: Amendment 1 reviewed: product and technical both APPROVED WITH CONDITIONS (see the brief, "Amendment 1: reviews and decisions"). Owner decision on the wrapper: option (b), `pf_cloud_operate.py` is renamed, so the owner re-pins `wrapper.sha256` after the phase 1 merge and after any rollback ([OP] steps, to be added to phase 1 and to the rollback on approval). Open for the owner: the `IMP-029` contract line, whether to waive part of the operator round trip, and the approval. The plan body is not changed until the amendment is approved.
- 2026-12-22: the owner approved Amendment 1 (conversation) and excluded `IMP-029/contract.md` line 235 by name. The brief header lines and this plan were updated: 14 agents, phase 1 has eight, the operator in the guard test, the `GUARD_FILES` step, the wrapper re-pin and rollback steps, the round trip, `workflow.md` line 576. No part of the operator round trip is waived.
