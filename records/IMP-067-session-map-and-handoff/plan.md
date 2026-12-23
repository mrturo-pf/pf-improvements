# Plan: measured session map

Date: 2026-12-22

Status: registered 2026-12-22; brief approved 2026-12-22; not started

Level: M

Scope: Ordered steps for `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 7).

## Dependencies

- Steps 1 to 3 touch no files and can run in parallel with anything. Step 5 never runs in parallel with `IMP-059` or the `IMP-060` follow-ups and runs only after `IMP-066` is merged.

## Steps

- [ ] 1. Record here, before any run: the three tasks and prompt text, the token and file-read sources, runs per arm (at least two), the Claude Code version, and the threshold of `brief.md` criterion 1.
- [ ] 2. Run each task as a fresh `pf-agt-code-explorer` without the map; record aggregated numbers.
- [ ] 3. Draft the map (at most 100 lines, stable facts only), run the same tasks with the map named in the prompt, and record the same numbers.
- [ ] 4. Decide with the owner: keep, adjust or close; record the decision and the evidence here. Close if the threshold is missed.
- [ ] 5. If kept: add the map, record the four-set freshness command, add the role pointers (after `IMP-066` merged), run `sync-agents.py` twice with a clean check, `check_docs.py --strict`, and `pf-agt-diff-reviewer` on the diff.

## Change log

- 2026-12-22: registered; product and technical gates passed with conditions, applied; the separate handoff template was dropped; brief approved.
