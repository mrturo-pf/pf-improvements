# Plan: agent naming (`pf-agt-*`)

Date: 2026-12-21

Status: draft; not started

Level: L

Scope: Ordered slices to rename the 13 project agents in two phases, with the name map and conditions of `brief.md`. Steps labeled [OP] are run by the owner or the main session, not by `pf-agt-git` (the guard files cannot be staged by it).

Related artifacts: `brief.md` (name map, conditions 1 to 12); `records/IMP-059-code-puppy-enforcement/brief.md`

## Dependencies

- Blocked by: `IMP-060` released or closed (`IMP-055` slice 1a closed 2026-12-21, with owner waivers).
- Never in parallel with `IMP-055`, `IMP-058`, `IMP-059` or `IMP-060`. Owner order: directly after `IMP-060`, before `IMP-059`.
- Blocks: `IMP-059` (it builds Code Puppy enforcement on the final names).

## Slice 0: preparation (`pf-base`)

- [ ] Inventory every occurrence of the 13 old names outside `records/` (`pf-base`, `pf-improvements`, `pf-svc-gateway-proxy` and `pf-db` docs, `.wibey/agents`) and the Code Puppy configuration outside the repository; record who renames each piece.
- [ ] Extend `test_agents_hook_drift.py` first (brief condition 4) and run it red against the current names where it should fail; keep it for both phases.
- [ ] Decide the exclusion list for the "no old name remains" command (brief condition 6) and write the command here.

## Phase 1: prefix only (7 agents)

Agents: orchestrator, architect, product-owner, tech-lead, tester, coder, git.

- [ ] Rename the role files in `.agents/roles/` and the adapters in `.claude/agents/` and `.wibey/agents/`; set the frontmatter `name:` to the new name; update `.agents/catalog.yaml` and `.agents/shared/*`.
- [ ] [OP] Guard files: `.claude/hooks/readonly_bash.py` (`OWN_HOOK_AGENTS`, `PF_GIT`, the read-only names), `hook_shell.py` (`GUARD_FILES` regex for `pf-agt-git.md`, with a test that the protected path exists in the real repository), `git_guard.py` messages, `scripts/sync-agents.py` (`EXPECTED`, `CLAUDE_ONLY`, probe keys, the two assertions of brief condition 2), the orchestrator's `Agent(...)` list.
- [ ] No aliases: remove the old names from every hook set; add the unknown-agent test with the old names and the variants `pf-agt-coder-2` and `PF-AGT-CODER` (brief condition 3).
- [ ] Update the tests that cite the names and the docs (`AGENTS.md`, `docs/agents/*`, `scripts/git/ecosystem-git-runbook.md`).
- [ ] [OP] `python3 scripts/sync-agents.py`; a second run is clean; delete old-name `.wibey/agents` files.
- [ ] Code Puppy: rename the in-repo adapters and the configuration located in slice 0.
- [ ] Hook suite and the consistency test pass; guard test per guarded agent (coder, git, tester) under the new name; record the results in the change log.
- [ ] Review the diff with `pf-reviewer` and `pf-security-reviewer`; both keep their current names until phase 2.
- [ ] Same-phase docs pull requests in `pf-improvements` (links to `.agents/roles/`), `pf-svc-gateway-proxy` and `pf-db`, merged right after; search for `.agents/roles/pf-` URLs (brief condition 7).
- [ ] Release phase 1 on its own: owner restarts open sessions; delegation round trip for each of the 7 agents.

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
