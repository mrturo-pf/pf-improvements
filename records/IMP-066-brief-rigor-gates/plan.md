# Plan: brief-rigor gates

Date: 2026-12-22

Status: registered 2026-12-22; brief approved 2026-12-22; Amendment 1 approved 2026-12-23; not started

Level: M

Scope: Ordered steps for `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 7; criteria 8 to 11, Amendment 1 approved 2026-12-23).

## Dependencies

- Never in parallel with `IMP-059`, `IMP-060` follow-ups or `IMP-063` slice 1 on the same role files.

## Steps

- [ ] 1. Confirm `IMP-059`, the `IMP-060` follow-ups and `IMP-063` slice 1 have no open pull request on the five role files. Read the five roles; list where each rule lands, one line per file.
- [ ] 2. `pf-agt-coder` edits only `.agents/roles/` planner, product-owner, tech-lead, architect and diff-reviewer; use the current agent names only (the hook suite checks names).
- [ ] 2b. In the same pass add criteria 8 and 9 to `pf-agt-diff-reviewer` and the optional table layout (10) to `pf-agt-planner`; same five files, no sixth. Write the two sample diffs for the criteria 8 and 9 checks inside `plan.md`, no new file, never in a role file; give the reviewer an allowed-file list in each run or it stops (role line 10).
- [ ] 3. Validate: the hook suite; `python3 modules/pf-svc-common/scripts/check_docs.py --root . --strict`; `python3 scripts/sync-agents.py` twice, then `git status --porcelain .claude/agents .wibey/agents` empty; `pf-agt-diff-reviewer` on the diff. Record the exact commands and counts here.
- [ ] 4. Publish: the owner, or the main session on the owner's order, commits and pushes (`pf-agt-git` cannot stage `.agents/`).
- [ ] 5. Pilot per criterion 7; record the result per practice under Change log. Not a release gate.

## Follow-ups (from the technical gate)

- F1 name the validation commands in step 3 (done above); F2 the pilot has an owner and a deadline; F3 confirm `IMP-067`'s file list before running both in parallel; F4 do not edit `workflow.md`.

## Change log

- 2026-12-22: registered; product and technical gates passed with conditions, applied; brief approved.
- 2026-12-23: Amendment 1 drafted from the `Decepticon` review (slop signatures, surgical-diff rule, criteria table, pilot extension); approved 2026-12-23 after both gates (conditions applied).
