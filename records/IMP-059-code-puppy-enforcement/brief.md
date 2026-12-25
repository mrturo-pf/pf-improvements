# Brief: Code Puppy enforcement of the agent limits

Date: 2026-12-20

Status: intake gates returned 2026-12-20 (product: approved with conditions; technical: approved with conditions, re-levelled to L); conditions applied; approved by the owner 2026-12-23 (conversation); released 2026-12-25 (pf-base PR 168, pf-improvements PR 239; acceptance criteria 1 to 4 met; probes P0 to P3 re-run 2026-12-25, all passed, P1 with a positive control); the owner sets the Project Status

Level: L

Scope: Decide and, if approved, implement how the agent limits that Claude Code enforces with hooks are enforced, or explicitly not offered, in Code Puppy (`.wibey`).

Related artifacts: `records/IMP-054-git-operations-agent/brief.md`; `records/IMP-054-git-operations-agent/contract.md`; `pf-base` `.agents/shared/runtime-boundaries.md`

Approved: 2026-12-23 by the owner (conversation): "IMP-059: Apruebo, registra el status en el project", the brief as written with its gate conditions applied; slice 2 stays stopped until the owner approves the slice 1 table in writing

Superseded-by: none

Type: security

## Objective

Close the gap that Code Puppy has no hook for any agent: today its read-only, no-git and guard-file limits are text in the role, not enforcement. Choose one outcome per agent: enforced by a Code Puppy mechanism, or not generated for Code Puppy at all.

## Level rationale

Level L (technical gate, 2026-12-20): it decides how a second runtime enforces what each agent may do, which `.agents/shared/change-levels.md` treats as a security control, and `scripts/sync-agents.py` is a guard file. The product gate proposed M; the technical level stands.

## Non-objectives

- No change to the Claude Code hooks or roles.
- No new hook or permission mechanism in this item: if the inventory shows one is needed, register a separate L item. Guard-file edits (`scripts/sync-agents.py`) happen only at the owner's order.
- No new agent and no widening of any agent's authority.
- No product-facing command.

## Affected repositories

`pf-base` (the adapters in `.agents/`, `scripts/sync-agents.py`, `.agents/shared/runtime-boundaries.md`).

## Scope

1. Inventory what Code Puppy can enforce (the `tools:` allowlist, `permissionMode`, hooks if any) from its own documentation (source and version recorded), not from memory. Live probes can only be run by the owner (Code Puppy has no runtime here) and are marked [OP].
2. A table with one row per agent, `pf-coder`'s no-git limit and each read-only agent individually: enforced (documentation source plus one live probe result; documentation alone counts as text-only), text-only residual (owner acceptance, with date), or not generated for Code Puppy (explicit owner consent per agent).
3. Apply the outcome, only after the owner approves the table in writing: `scripts/sync-agents.py`, the shared boundaries text, deletion of any stale `.wibey/agents/*.md`, and a check that the `pf-orchestrator` role and the root `AGENTS.md` delegation text still hold for a reduced Code Puppy roster.

## Constraints

- Public repository: no credentials or account identifiers in any artifact.
- Guard files are edited only at the owner's order.
- Do not claim enforcement that was not probed live.

## Acceptance criteria

1. The table of agents against Code Puppy enforcement (enforced, text-only, not generated) is recorded with its evidence: a documentation source and version for each mechanism, plus one live probe per "enforced" cell.
2. Every agent whose limit cannot be enforced in Code Puppy is either not generated there (owner consent) or documented as text-only with the owner's dated acceptance, as a residual against `runtime-boundaries.md` lines 3 and 4 ("prompts are not a substitute for enforcement").
3. `python3 scripts/sync-agents.py` exits 0 and a second run leaves `git status` clean; the Code Puppy roster equals the expected roster minus the Claude-only agents and matches the table; the hook suite passes (`uv run --no-project --with pytest python -m pytest -q .claude/hooks/tests`), including `test_agents_hook_drift.py`.
4. The result is recorded in `docs/agents/hardening-status.md`, and `runtime-boundaries.md` states the Code Puppy outcome and accepted residual per agent, with no line claiming enforcement that was not probed.

## Cost

$0 infrastructure; effort about half a day for the inventory and the table (inferred); implementation depends on the outcome. Cheaper alternative considered: keep the text-only limits (the current state, which the owner accepts until this lands); this is not a cost-free option, because it needs the owner's explicit acceptance of a residual against the shared policy (`runtime-boundaries.md` lines 3 and 4). Until this lands, a Code Puppy `pf-coder` can commit, push and use `gh` with the stored token.

## Debt with owners

- Discovered in `IMP-054` (its slice 5 close-out), 2026-12-20; owner `pf-base`.
- Order: it touches `scripts/sync-agents.py`, `runtime-boundaries.md` and `hardening-status.md`, the same files as `IMP-058` and `IMP-055` slice 1a (closed 2026-12-21), so it never runs in parallel with them. Owner decision 2026-12-20: Project `Queue rank` 7, directly after `IMP-055`. Slice 1 (the inventory) is read-only and can run earlier.
- Owner decisions 2026-12-20: (1) the shell-capable Code Puppy adapters are NOT stopped now; the interim exposure is accepted until this item lands. (2) Code Puppy is not the normal runtime, but it is the contingency when Claude Code is unavailable, so the adapters must stay available and prepared: "not generated for Code Puppy" is acceptable only for an agent the contingency does not need; every agent the contingency needs must be either enforced or an accepted, dated text-only residual.
