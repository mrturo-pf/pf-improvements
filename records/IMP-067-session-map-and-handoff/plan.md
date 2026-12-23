# Plan: measured session map

Date: 2026-12-22

Status: registered 2026-12-22; brief approved 2026-12-22; Amendment 1 approved 2026-12-23; not started

Level: M

Scope: Ordered steps for `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 7; criteria 8 to 12, Amendment 1 approved 2026-12-23).

## Dependencies

- Steps 1 to 3 touch no files and can run in parallel with anything. Step 5 never runs in parallel with `IMP-059` or the `IMP-060` follow-ups and runs only after `IMP-066` is merged.

## Steps

- [ ] 1. If Amendment 1 is approved, the three tasks follow criterion 9 (the plan marks which is code and which is documentation); if step 2 has already run without them, the graph arm is dropped. Record here, before any run: the three tasks and prompt text, the token and file-read sources, runs per arm (at least two), the Claude Code version, and the threshold of `brief.md` criterion 1.
- [ ] 2. Run each task as a fresh `pf-agt-code-explorer` without the map; record aggregated numbers.
- [ ] 3. Draft the map (at most 100 lines, stable facts only), run the same tasks with the map named in the prompt, and record the same numbers.
- [ ] 3b. Pin the `graphify` version; build the AST-only graph on a scratch `git archive` copy outside the workspace; run the same tasks with the report pasted into the prompt (the explorer's read hook may block a report kept outside the workspace); record the same numbers, the per-task split (criterion 9) and the no-network evidence (criterion 10).
- [ ] 4. Decide with the owner: keep, adjust or close; record the decision and the evidence here. Close if the threshold is missed.
- [ ] 5. If kept: add the map, record the four-set freshness command, add the role pointers (after `IMP-066` merged), run `sync-agents.py` twice with a clean check, `check_docs.py --strict`, and `pf-agt-diff-reviewer` on the diff.

## Change log

- 2026-12-22: registered; product and technical gates passed with conditions, applied; the separate handoff template was dropped; brief approved.
- 2026-12-23: Amendment 1 drafted from the `graphify` review (third measurement arm, fit check, safety evidence, outcomes, freshness-test option); approved 2026-12-23 after both gates (conditions applied).
