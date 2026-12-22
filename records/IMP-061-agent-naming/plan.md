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

- [x] (2026-12-22, see the change log) Inventory every occurrence of the 14 old names outside `records/` (`pf-base`, `pf-improvements`, `pf-svc-gateway-proxy` and `pf-db` docs, `.wibey/agents`) and the Code Puppy configuration outside the repository; record who renames each piece. The exclusion list keeps `records/` and, by name, `records/IMP-029-scheduler-workload-authentication/contract.md` line 235 (owner decision, 2026-12-22); `improvements/workflow.md` line 576 is not excluded and is renamed in phase 1.
- [ ] Extend `test_agents_hook_drift.py` first (brief condition 4) and run it red against the current names where it should fail; keep it for both phases.
- [x] (2026-12-22) The "no old name remains" command and its exclusion list (brief condition 6). Run it in each repository after a phase and expect no output, except the exclusions named here. With `P` set to the pattern:
  `P='(^|[^[:alnum:]_-])pf-(orchestrator|architect|product-owner|tech-lead|tester|coder|git|cloud-operator|reviewer|security-reviewer|domain-reviewer|reader|cloud-reader|thinker)([^[:alnum:]_-]|$)'`
  - `pf-base`: `git grep -nE "$P" -- . ':!improvements' ':!modules' ':!postman' ':!.agents/README.md'` (the README holds the name map of the owner decision, so it is excluded by name), then the deliberate old-name strings of the guard tests (the unknown-agent tests of brief condition 3) are the only expected lines, and each is listed in the change log.
  - `pf-improvements`: `git grep -nE "$P" -- . ':!records' ':!improvements.json' ':!index.md' ':!generated' ':!portfolio-roadmap.md'`; the dated roadmap notes are excluded as history, and `records/IMP-029-scheduler-workload-authentication/contract.md` line 235 is excluded by name (owner decision, 2026-12-22).
  - `pf-svc-gateway-proxy` and `pf-db`: `git grep -nE "$P"` with no exclusion.
  - Links: `git grep -n ".agents/roles/pf-"` in the four repositories returns nothing (brief condition 7).
  Dry run on 2026-12-22 before any rename: `pf-base` 464 lines, `pf-improvements` 22 lines (4 more in the excluded roadmap), `pf-svc-gateway-proxy` 3, `pf-db` 2.

## Phase 1: prefix only (8 agents)

Agents: orchestrator, architect, product-owner, tech-lead, tester, coder, git, cloud-operator (Amendment 1; no `.wibey/agents` or Code Puppy copy, it is `CLAUDE_ONLY`).

- [x] Rename the role files in `.agents/roles/` and the adapters in `.claude/agents/` and `.wibey/agents/`; set the frontmatter `name:` to the new name; update `.agents/catalog.yaml` and `.agents/shared/*`.
- [x] [OP] Guard files: `.claude/hooks/readonly_bash.py` (`OWN_HOOK_AGENTS`, `PF_GIT`, the read-only names), `hook_shell.py` (`GUARD_FILES` regex for `pf-agt-git.md` and `pf-agt-cloud-operator.md`, with a test that both protected paths exist in the real repository and that the old `pf-cloud-operator.md` path no longer exists), `OPERATOR_AGENTS`, `operator_guard.py`, `pf_cloud_operate.py` and the `coder_guard.py` message for the operator, the `CLAUDE_PROBES` key, the role heading, `git_guard.py` messages, `scripts/sync-agents.py` (`EXPECTED`, `CLAUDE_ONLY`, probe keys, the two assertions of brief condition 2), the orchestrator's `Agent(...)` list.
- [x] No aliases: remove the old names from every hook set; add the unknown-agent test with the old names and the variants `pf-agt-coder-2` and `PF-AGT-CODER` (brief condition 3).
- [x] Update the tests that cite the names and the docs (`AGENTS.md`, `docs/agents/*`, `scripts/git/ecosystem-git-runbook.md`).
- [x] [OP] `python3 scripts/sync-agents.py`; a second run is clean; delete old-name `.wibey/agents` files.
- [ ] Code Puppy: rename the in-repo adapters and the configuration located in slice 0. In-repo adapters done (2026-12-22); the file `~/.code_puppy/agents/pf-orchestrator.json` is the owner's to rename and stays open.
- [x] Hook suite and the consistency test pass; guard test per guarded agent (coder, git, tester, cloud-operator) under the new name; the operator test sends the exact wrapper line in `default` mode with the old name and the variants and expects a block, not `ask`, and keeps the `ask` case and the deny-outside-default-mode case under the new name; the roster test asserts that `OPERATOR_AGENTS`, `CLAUDE_ONLY` and the `CLAUDE_PROBES` keys are subsets of `EXPECTED`; record the results in the change log.
- [x] Review the diff with `pf-reviewer` and `pf-security-reviewer`; both keep their current names until phase 2.
- [x] (2026-12-22) Same-phase docs pull requests in `pf-improvements` (links to `.agents/roles/`, and `workflow.md` line 576), `pf-svc-gateway-proxy` and `pf-db`, merged right after; search for `.agents/roles/pf-` URLs (brief condition 7).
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
- 2026-12-22: slice 0 started after `IMP-060` was released and Amendment 1 merged (`pf-base` main `9745ba7`, `pf-improvements` main `add5c88`). Inventory of the 14 old names as whole words (`pf-<name>` not followed by a letter or hyphen), counted on tracked files outside `records/` with a script run on 2026-12-22 (counts are of this day and will move): `pf-base` 68 files and 730 hits (`.agents` 358, `.claude` 169, `docs` 134, `.wibey` 33, `scripts` 32, root 4); `pf-improvements` 7 files and 34 hits (root files 31, `generated/` 3); `pf-svc-gateway-proxy` 1 file with 3 hits in `AGENTS.md` (`pf-reviewer`, `pf-tester`, `pf-coder`) plus two mentions of `pf-cloud-reader` in `docs/agent-read-role.md` and `scripts/create_pf_agent_read_role.sh`; `pf-db` 2 hits, one in `docs/` and one in `scripts/`; `postman/` none. Who renames each piece: the owner or the main session for the guard files and the tests that cite them (`.claude/hooks/*`, `scripts/sync-agents.py`); the main session through `pf-coder` for the remaining `pf-base` text and the module docs; `pf-git` publishes everything except the guard files and `.agents/roles/`. Code Puppy configuration outside the repository: one file, `~/.code_puppy/agents/pf-orchestrator.json`, with the keys `name`, `display_name`, `description`, `system_prompt` and `tools`, naming only `pf-orchestrator`; the owner renames it (phase 1) because it is outside the repository. Other Code Puppy state (history, autosaves, spill files) is not configuration and is not renamed. `.wibey/agents` has 11 adapters (the operator, `pf-git` and `pf-cloud-reader` are `CLAUDE_ONLY`). The config directories `pf-agent-gcloud`, `pf-agent-neon` and `pf-agent-operator` stay (non-objective). Open: the exclusion command and the red drift test are still to do.
- 2026-12-22: phase 1 implemented in `pf-base` on branch `feat/imp-061-phase-1`, not committed yet. A scripted word-boundary replacement of the eight names across tracked text files (39 files, 402 replacements), the eight role files renamed, the Claude adapters rebuilt under the new names and the adapters regenerated with `sync-agents.py` (two runs clean, 14 Claude and 11 Code Puppy adapters), old `.wibey` adapters removed, `GUARD_FILES` in `hook_shell.py` edited by hand to `pf-agt-(?:git|cloud-operator)`, the roster test of slice 0 extended (13 tests that were red now pass), and the name map added to `.agents/README.md`. Evidence: hook suite 1319 passed, `check_docs.py` 0 findings, language check passed, old-name command 0 lines (README excluded). `pf-reviewer` READY (the 22 renamed files differ from their old versions only by the names; one Low fixed: a literal old name left in `test_readonly_bash_agent_type.py`) and `pf-security-reviewer` CLEAR (hooks protect the same agents, `GUARD_FILES` covers both new role paths, no adapter gained or lost a permission, the wrapper edit is one docstring line). Decision recorded: `docs/agents/hardening-status.md` and `docs/agents/scope-check-proposal.md` now use the new names in their dated text; the README table is the equivalence reference. Open: publication of `pf-base` by the owner (guard files and `.agents/roles/` cannot be staged by `pf-agt-git`), the wrapper re-pin, the Code Puppy file, restarting sessions, the docs pull requests in the other repositories, the delegation round trip for each of the 8 agents, and the acceptance of phase 1. Note: from this point the project agent types in a session carry the new names (`pf-agt-git`, `pf-agt-coder`, and so on); briefs must use them.
- 2026-12-22: the same-phase docs pull requests are merged: `pf-improvements` #192 and `pf-svc-gateway-proxy` #52 (reported merged by the owner). `pf-db` needed no pull request: it holds none of the eight renamed names and no `.agents/roles/pf-` URL (checked with `git grep`); its two phase 1 slice 0 hits are phase 2 agents. Still open for phase 1: the `pf-base` publication, the `wrapper.sha256` re-pin, the Code Puppy file, the delegation round trip for each of the 8 agents, and the acceptance.
