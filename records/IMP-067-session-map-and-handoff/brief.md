# Brief: measured session map

Date: 2026-12-22

Status: registered 2026-12-22; owner approved the registration in the conversation; Issue [#154](https://github.com/mrturo-pf/pf-base/issues/154); brief approved 2026-12-22; Amendment 1 approved 2026-12-23; measured 2026-12-24; closed 2026-12-24 without a map (outcome 11c)

Level: M (documentation and one measurement; no hook, guard or code)

Scope: Measure first, then decide. (a) Measure how much the PF agents re-read the workspace at the start of a task (before and after, local, no promised numbers). (b) Only if the measurement justifies it, add a short "what lives where, and what not to open" map (no separate handoff format: the checkpoint format of the orchestrator role is reused). Nothing is injected automatically.

Related artifacts: `modules/INDEX.json`, `scripts/update-workspace.py`, `.agents/roles/pf-agt-code-explorer.md`, `.agents/roles/pf-agt-orchestrator.md` (checkpoint duty of `IMP-060`); upstream ideas (read, not copied): `token-architect` (short map, `antes-y-despues`, `traspaso.md`), `gstack` (`context-save`).

Product-review: approved with conditions (pf-agt-product-owner, 2026-12-22; conditions applied below)

Tech-review: approved with conditions (pf-agt-tech-lead, 2026-12-22; blocking conditions 1 to 6 applied below)

Architect: not required

Approved: 2026-12-22 by the main session on the owner's conversation order (the owner agreed to approval if the gates passed): both gates passed with conditions, all applied here. Reserved owner decisions taken as proposed by the gates: saving threshold of a median 20% total input-token drop; the separate handoff template is dropped (the owner may re-level to L to keep it).

Superseded-by: none

Type: process

## Problem

Each session and each explorer starts by reading `AGENTS.md` files and directories again. There is no measure of that cost and no standard handoff when an improvement continues in another session; checkpoints live in the owner's private memory.

## Objectives and acceptance criteria

1. Before any run, the plan records: the three recurring read-only tasks and their exact prompt text; the token source (the `usage` fields of each run's subagent transcript: `input_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `output_tokens`); the file-read count (distinct paths from `Read` and from Bash reads such as `cat` and `rg`); at least two runs per arm with the same model, prompt and workspace commit; the Claude Code version; and the pass threshold: a median total input-token drop of at least 20% across the three tasks, no loss of correctness, the map's own tokens counted against the "with map" arm. Only aggregated numbers enter the plan (no transcript excerpts, session ids or paths outside the repository). Check: the plan holds these items before step 2.
2. If the threshold is missed, the improvement closes without the map (Closed, evidence kept); a map nobody needs is not added. Stop and report if the measurement alone exceeds about 1 d.
3. If kept, the map is one file of at most 100 lines under `docs/agents/`. It lists only stable facts: repository name and path, a link to the root `AGENTS.md` repository map and to each local `AGENTS.md`, and a do-not-open list. No branch, commit or clean-tree fields, no copy of the root repository map, no personal data or secrets. The do-not-open list is advisory for exploration and planning only: `pf-agt-diff-reviewer` and `pf-agt-sec-reviewer` ignore it, it never lists a file just to hide it, and it does not restate paths the guards already block.
4. Freshness check: a recorded local one-line command compares four sets that must match exactly (repository names in the map, the `name` values in `modules/INDEX.json`, the directories under `modules/`, the rows of the root repository map); run at every map edit and every module add or remove. `check_docs.py --strict` stays a link check only. `modules/INDEX.json` is git-ignored, so CI cannot run this check.
5. No separate handoff template. Cross-session handoffs reuse the checkpoint format of the orchestrator role (`IMP-060`) in the plan change log; Issues keep their role. A separate template needs a re-level to L.
6. If kept, agents only use the map once pointers are added to the four roles that start from the root `AGENTS.md` and `modules/INDEX.json` (`pf-agt-code-explorer`, `pf-agt-planner`, `pf-agt-orchestrator`, `pf-agt-architect`), and to `AGENTS.md` if touched. These edits run only after `IMP-066` is merged, are published by the owner or the main session on the owner's order (`pf-agt-git` cannot stage `.agents/`), never in parallel with `IMP-059` or the `IMP-060` follow-ups, followed by `sync-agents.py` and its clean check.
7. No hook, `SessionStart` injection or guard change; a hook would be a separate intake that reads the measurement.

## Non-objectives

- No plugin install, no copied upstream files, no committed measurement script (the measurement is a one-off read-only command written in the plan), no automatic indexing engine.
- No state register that duplicates the Project or the Issues.

## Affected repositories

`pf-base` (the map and, only if kept, the role pointers) and `pf-improvements` (records).

## Dependencies and order

- Does not depend on `IMP-066`; its optional role-pointer step comes after `IMP-066` is merged. Never in parallel with `IMP-059` on `AGENTS.md` or role files.
- Rollback: revert the documentation pull request.
- Cost: none beyond the tokens of the measurement.

## Queue

Position `3g7` in `portfolio-roadmap.md`, directly after `IMP-066` (`3g6`) and before `IMP-059`; Project `Queue rank` 13. This is an owner decision: it yields to any correctness, security or cost item, and it takes no `AGENTS.md` or role-file work in parallel with `IMP-059`. The Project owns the numbers and wins on a difference. Effort about 0.5 d is inferred; stop at about 1 d.

## Amendment 1 (approved 2026-12-23)

Source: owner order (conversation, 2026-12-23) after reading `graphify` (AST-only knowledge graph, `ARCHITECTURE.md` whose test imports every symbol it names). Product-review and tech-review: approved with conditions (2026-12-23; applied). Approved: Amendment 1 approved 2026-12-23 by the owner's conversation order ("run the intake and, if everything is OK, treat the amendments as approved"); both gates returned approved with conditions, all applied above. Reserved decisions taken as proposed: the freshness check stays the recorded one-line command (the `unittest` is an option only if the map is kept), and the safety evidence is the `--offline` run with the enforced no-model settings, no network-denying sandbox required. Nothing here installs `graphify` into the workspace.

8. Third arm. The measurement of criterion 1 gets a third arm, "with a generated graph report", beside "no map" and "hand-written map". The graph is built by `graphify` in AST-only mode (no model call, no key) on a scratch copy of git-tracked files only (for example `git archive` of one checkout into a directory outside the workspace), never on the working tree: the modules have git-ignored `secrets/` folders. The package version is pinned in the plan; it is run as `uvx --from graphifyy==<version> graphify` (PyPI project `graphifyy`, double y, checked against upstream `pyproject.toml`; never `uvx graphify`, which resolves a different name), never `graphify install`, never a hook, never its MCP server, and nothing is written into any PF repository. Fetching the package is an external network action (`.agents/shared/runtime-boundaries.md:13`): the owner, or the main session on the owner's quoted command, runs the fetch and the build; no subagent runs `graphify` or `uvx`. Fetch with `--no-build` (wheels only) and `--exclude-newer <date recorded in the plan>`; the run itself uses `--offline`. No model call, enforced: `GRAPHIFY_BACKEND=none`, `--code-only`, under `env -i` with only `PATH` (it must not contain the `claude` binary) and `HOME` set to the scratch directory, so no API key, AWS variable or Claude CLI is reachable; the plan records the stderr line confirming `GRAPHIFY_BACKEND=none`. `HOME`, `XDG_CACHE_HOME`, `UV_CACHE_DIR` and `UV_TOOL_DIR` point inside the scratch directory and `GRAPHIFY_QUERY_LOG_DISABLE=1` is set, so deleting the scratch directory is the whole cleanup; the plan records that no `~/.cache/graphify*` or `~/.graphify` entry was created. The report's own tokens count against the arm, as for the map. Each arm uses the same three tasks and prompts. The scratch copy is deleted after the run; no graph output enters any PF repository or this plan beyond aggregated token counts. Effort cap: if the graph arm needs more than about 0.25 d beyond the base measurement, drop it, record why, and the base item continues (the stop rule of criterion 2 does not apply to this optional arm).
9. Fit check. AST extraction maps code only. At least one of the three recurring tasks must be a code-tracing task (so the arm can win) and at least one a documentation or role task (so its limit shows). The plan records which is which. If the graph arm helps only the code task, the result is reported per task and the threshold of criterion 1 still decides on the median.
10. Safety evidence, `owner-checked`, recorded before the graph arm's result is counted (if it cannot be shown, the arm is void): the plan records that the AST-only run made no network call (the `--offline` run together with the enforced no-model settings above, or a run inside a network-denying sandbox) and that the scratch copy held no ignored or untracked file. A third-party package that reads the workspace is supply-chain input; the lockfile and install-script checks of `IMP-064` are applied to it if that item is merged first.
11. Outcomes. (a) Graph arm meets the threshold and beats the hand-written map: propose a separate intake, never started by this item (no adoption work inside IMP-067; Level L: it would touch agent configuration, hooks or the `AGENTS.md` rules) for a durable adoption; this item still closes with the evidence. (b) Hand-written map wins: criteria 3 to 7 proceed as written. (c) Neither meets the threshold: close without a map (criterion 2). The `graphify` hooks (`PreToolUse` redirect of Grep and Read, `SessionStart` after compaction) are not adopted by this item in any outcome: they overlap the PF guards and change which reads are allowed.
12. Freshness check, design option (reserved owner decision). Criterion 4's recorded one-line command stays the default. Option: a small stdlib `unittest` under `scripts/quality/tests/` that asserts the four sets match, the pattern `graphify` uses so a document cannot drift from the code it names. The test fails, never skips, when `modules/INDEX.json` is absent. `scripts/quality/` cannot be staged by `pf-agt-git`, so the owner publishes it, and it waits for `IMP-064` on the same directory. It is a new committed file, so it is chosen only if the map is kept and the owner prefers a test to a command; it is local-only (`modules/INDEX.json` is git-ignored, so CI cannot run it).

Non-objectives added: no `graphify` install into any PF repository, no `graphify-out/` committed, no semantic (model) extraction of documents, no cross-repository graph server, no use of its hosted service.

## Closure (2026-12-24)

Closed without a map on the owner's order of 2026-12-24 (conversation), by criterion 2 and outcome 11c. Evidence in `plan.md`: the hand-written map cut the median total input tokens by 1.1% and the generated graph report raised them by 44.6%, against a 20% threshold, with no loss of correctness in any of the 18 runs. Criteria 3 to 7 and 12 do not apply: no map file, freshness check, role pointer or `unittest` was added, and nothing was changed in `pf-base`. Residual risk: two runs per arm, one model (`claude-haiku-5-5`) and three tasks; a different workload could behave differently, and a new intake would have to start from this evidence.
