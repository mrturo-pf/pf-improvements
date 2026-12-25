# Plan: measured session map

Date: 2026-12-22

Status: registered 2026-12-22; brief approved 2026-12-22; Amendment 1 approved 2026-12-23; closed 2026-12-24 without a map

Level: M

Scope: Ordered steps for `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 7; criteria 8 to 12, Amendment 1 approved 2026-12-23).

## Dependencies

- Steps 1 to 3 touch no files and can run in parallel with anything. Step 5 never runs in parallel with `IMP-059` or the `IMP-060` follow-ups and runs only after `IMP-066` is merged.

## Steps

- [x] 1. If Amendment 1 is approved, the three tasks follow criterion 9 (the plan marks which is code and which is documentation); if step 2 has already run without them, the graph arm is dropped. Record here, before any run: the three tasks and prompt text, the token and file-read sources, runs per arm (at least two), the Claude Code version, and the threshold of `brief.md` criterion 1.
- [x] 2. Run each task as a fresh `pf-agt-code-explorer` without the map; record aggregated numbers.
- [x] 3. Draft the map (at most 100 lines, stable facts only), run the same tasks with the map named in the prompt, and record the same numbers.
- [x] 3b. Pin the `graphify` version; build the AST-only graph on a scratch `git archive` copy outside the workspace; run the same tasks with the report pasted into the prompt (the explorer's read hook may block a report kept outside the workspace); record the same numbers, the per-task split (criterion 9) and the no-network evidence (criterion 10).
- [x] 4. Decide with the owner: keep, adjust or close; record the decision and the evidence here. Close if the threshold is missed.
- [x] 5. (not applicable: closed without a map) If kept: add the map, record the four-set freshness command, add the role pointers (after `IMP-066` merged), run `sync-agents.py` twice with a clean check, `check_docs.py --strict`, and `pf-agt-diff-reviewer` on the diff.

## Measurement protocol (step 1, recorded 2026-12-24, before any run)

- Fixed conditions: Claude Code 2.1.352; workspace commit `pf-base` `54414c5` (module checkouts as of that date, `pf-svc-income` `b6b9681`); same model for every run; subagent `pf-agt-code-explorer`, fresh per run; at least 2 runs per arm (3 arms: no map, hand-written map, generated graph report). If a checkout moves between arms the run is repeated.
- Token source: the `usage` fields of each run's subagent transcript (`input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `output_tokens`); total input = the first three summed. File-read count: distinct paths from `Read` and from Bash reads (`cat`, `rg`, `git -C ... show/grep`). Only aggregated numbers enter this plan.
- Tasks (same prompt text in every arm; the map or report is named or pasted after the prompt and counted against its arm):
  - T1 (code tracing): "In `pf-svc-income`, which module validates the incoming `X-Request-ID`, which module propagates it to the reference-service client, and which test covers each? Give `path:line`."
  - T2 (documentation): "A new field is added to a `pf-svc-user` response. List every repository and file that must change in the same change according to the ecosystem rules, in the order the rules require."
  - T3 (role/hook): "Which hook blocks `pf-agt-git` from staging files, which top-level paths does it protect, and where is that check in the hook? Give `path:line`."
- Correctness: the answer is correct when every named path exists and the conclusion matches the root `AGENTS.md` and the code; it is checked by the main session against a reference answer written before the first run (kept in this change log as a pass/fail note only).
- Threshold (brief criterion 1): median total input-token drop of at least 20% across the three tasks, no loss of correctness, map or report tokens included.
- Graph arm (criteria 8 to 10): `graphify` version, `--exclude-newer` date and the stderr `GRAPHIFY_BACKEND=none` line are recorded at step 3b, before that arm's result counts; the owner or the main session on the owner's quoted command runs the fetch and build.

- Reference answers (written 2026-12-24 before any run; pass = the named points are present with existing paths): T1 = `src/payroll/interfaces/api/request_correlation.py` validates (`validate_request_id`, middleware) and `src/payroll/infrastructure/http/_http_client.py` propagates via `get_or_create_request_id`; tests `tests/unit/interfaces/test_request_correlation.py` and `tests/unit/infrastructure/http/test_request_correlation_propagation.py`. T2 = `pf-svc-user` change plus its `docs/api.md` in the same change, Postman collection and environments in `pf-postman`, known consumers (`pf-svc-gateway-proxy`, clients), then end-to-end validation. T3 = `.claude/hooks/git_guard.py` around line 148, protecting `.claude`, `.agents`, `.githooks`, `.github` and `scripts/quality/`.

## Baseline results, arm "no map" (step 2, 2026-12-24; aggregated only)

Model of every run: `claude-haiku-5-5` (the explorer's own model). Total input = `input_tokens` + `cache_creation_input_tokens` + `cache_read_input_tokens`, summed over the API calls of the run. Reads = approximate distinct paths/read commands.

| Task | Run | Total input | Output | Reads | Correct |
| --- | --- | --- | --- | --- | --- |
| T1 | A | 185,523 | 3,505 | 8 | yes |
| T1 | B | 154,955 | 3,304 | 7 | yes |
| T2 | A | 200,441 | 5,130 | 10 | yes |
| T2 | B | 296,659 | 7,399 | 12 | yes |
| T3 | A | 261,256 | 4,983 | 13 | yes |
| T3 | B | 282,396 | 4,631 | 6 | yes |

Per-task medians: T1 170,239; T2 248,550; T3 271,826. The 20% threshold means each arm's medians must be at or below about 136,000 (T1), 199,000 (T2) and 217,000 (T3), counting the map's own tokens. Run-to-run spread is up to 48% (T2), so two runs per arm may be too few to see a 20% effect; step 3 should use three runs if the first two are inconclusive.

## Results, arm "hand-written map" (step 3, 2026-12-24; aggregated only)

Draft map of about 45 lines (stable facts: repository table, where things live, do-not-open list), named in the prompt; its own reading is counted in the run. Same model, prompts and commit as the baseline. All 6 runs correct.

| Task | Run | Total input | Output |
| --- | --- | --- | --- |
| T1 | A | 222,579 | 4,482 |
| T1 | B | 200,847 | 4,906 |
| T2 | A | 201,326 | 4,650 |
| T2 | B | 150,288 | 3,961 |
| T3 | A | 269,505 | 3,595 |
| T3 | B | 268,072 | 4,110 |

Median per task against the baseline: T1 211,713 vs 170,239 (+24.4%, worse); T2 175,807 vs 248,550 (-29.3%); T3 268,789 vs 271,826 (-1.1%). Median of the three drops: **1.1%**, against the 20% threshold: **missed**. The map helped only T2 (the documentation task whose answer sits in the root `AGENTS.md`) and cost more on the code task T1. The draft map was deleted after the run (never committed). The graph arm was run afterwards on the owner's order (next section).

## Results, arm "generated graph report" (step 3b, 2026-12-24; aggregated only)

Tool: `graphifyy==0.9.131` (wheel published 2026-12-18; the 0.9.133 of 2026-12-23 was avoided as too new), fetched with `--no-build --exclude-newer 2026-12-19`, run `--offline` with `GRAPHIFY_BACKEND=none`, `GRAPHIFY_QUERY_LOG_DISABLE=1`, under `env -i` (only `PATH` and a scratch `HOME`, cache and tool dirs). AST-only build (`update --no-cluster`, then `cluster-only --no-label --no-viz`) on a scratch `git archive` copy of git-tracked files of `pf-svc-income` plus `.claude`, `.agents`, `AGENTS.md`, `docs` and `scripts` of `pf-base`: 323 code files, 5,336 nodes, 259 communities, report of about 48 KB and 918 lines, "Token cost: 0 input, 0 output". Run by the main session on the owner's order of 2026-12-24; no subagent ran `graphify`.

Safety evidence (criterion 10): no network call (the run used `--offline` with no model backend; no network-denying sandbox); the scratch held only tracked files (`secrets/` held only its tracked `README.md` and `.gitignore`); no `~/.graphify` or `~/.cache/graphify*` entry in the real home; the scratch directory was deleted. Deviations (not accepted by the owner; the graph arm is therefore informational only, and the closure does not depend on it because the hand-written map alone missed the threshold): `--code-only` was not passed (`update` and `cluster-only` are AST-only and made no model call); the stderr line confirming `GRAPHIFY_BACKEND=none` was not printed by this version (the report's zero token cost is the evidence instead), and the report was placed temporarily in the workspace (`docs/agents/`, untracked, deleted afterwards) and named in the prompt instead of pasted, because the explorer cannot read outside the workspace; the tokens counted are the same.

| Task | Run | Total input | Output |
| --- | --- | --- | --- |
| T1 | A | 352,119 | 5,325 |
| T1 | B | 281,807 | 4,690 |
| T2 | A | 399,365 | 5,350 |
| T2 | B | 319,687 | 5,791 |
| T3 | A | 308,192 | 3,258 |
| T3 | B | 384,221 | 3,716 |

Medians against the baseline: T1 316,963 vs 170,239 (+86%); T2 359,526 vs 248,550 (+45%); T3 346,207 vs 271,826 (+27%). Median of the drops: **-44.6%** (worse), threshold 20%: **missed**. All 6 runs correct, but the report is a community listing with generic labels (`--no-label`) that the explorers used only as orientation and then verified in the code, so its roughly 12k tokens were re-read on every call without replacing any read. Per task: no task improved, including the code task T1 (criterion 9).

Outcome (criterion 11c): neither the hand-written map (median drop 1.1%) nor the graph report (-44.6%) meets the threshold. Recommendation: close without a map; the evidence stays in this plan.

## Change log

- 2026-12-24: step 4 decided by the owner: close without a map; step 5 not applicable. Brief and roadmap updated.
- 2026-12-24: step 3b done on the owner's order (graph arm: median drop -44.6%, threshold missed); scratch and draft report deleted. Step 4 (decision) pending the owner.
- 2026-12-24: step 3 done (median drop 1.1%, threshold missed; draft map deleted); step 3b was first deferred, then run on the owner's order (see the graph-arm section). Recommendation: close without a map (criterion 2, outcome c), pending the owner's decision at step 4.
- 2026-12-24: step 2 done (6 runs, all correct, table above).
- 2026-12-24: step 1 recorded (protocol above); T1 is code, T2 and T3 are documentation or role tasks (criterion 9). T3 reworded and reference answers added the same day, still before any run.

- 2026-12-22: registered; product and technical gates passed with conditions, applied; the separate handoff template was dropped; brief approved.
- 2026-12-23: Amendment 1 drafted from the `graphify` review (third measurement arm, fit check, safety evidence, outcomes, freshness-test option); approved 2026-12-23 after both gates (conditions applied).
