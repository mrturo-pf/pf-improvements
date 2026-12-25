# Plan: Code Puppy enforcement of the agent limits

Date: 2026-12-20

Status: released 2026-12-25 (pf-base PR 168, pf-improvements PR 239; acceptance criteria 1 to 4 met; probes P0 to P3 re-run 2026-12-25, all passed, P1 with a positive control); the owner sets the Project Status; slices 1 and 2 done

Level: L

Scope: Ordered slices to inventory and settle Code Puppy enforcement of the agent limits.

Related artifacts: `brief.md`; `records/IMP-054-git-operations-agent/brief.md`

Approved: 2026-12-23 by the owner (conversation): "IMP-059: Apruebo, registra el status en el project", the brief as written with its gate conditions applied; slice 2 stays stopped until the owner approves the slice 1 table in writing

## Dependencies

- Blocked by: the `IMP-054` close-out and the merge of pf-base pull request #133 (`gh run list`); never in parallel with `IMP-058` or `IMP-055` slice 1a (closed 2026-12-21; same files).
- Blocks: none.

## Slices

### Slice 1: inventory and decision table

- [x] Read Code Puppy's own documentation for the `tools:` allowlist, `permissionMode` and hooks; record the source and version. Done 2026-12-24 in `slice1-inventory.md` (Code Puppy 0.1.85; `.wibey/agents` is not loaded).
- [x] [OP] Live probes in Code Puppy, run by the owner: one per cell claimed as enforced. Documentation alone counts as text-only.
- [x] Table: each agent individually (including `pf-coder`'s no-git limit) against enforced, text-only (owner acceptance, dated) or not generated (owner consent).
- [x] Stop: slice 2 starts only after the owner approves the table in writing. If a new hook or permission mechanism is needed, register a separate L item.

### Slice 2: apply [OP]

- [x] The owner opens the guard files (order of 2026-12-25). Update `scripts/sync-agents.py` and `.agents/shared/runtime-boundaries.md` per the table; delete any stale `.wibey/agents/*.md`. Done: `.wibey/agents` has no stale file and is kept by owner decision 2026-12-25; the generated `.code_puppy/agents/*.json` are the adapters Code Puppy loads.
- [x] Carried over from `IMP-061` (owner waiver of tech-lead condition 2, 2026-12-22): add a check to `scripts/sync-agents.py`, or a test, that the `.wibey/agents` file set equals `EXPECTED - CLAUDE_ONLY`, so a leftover or old-name `.wibey` file fails. Today the script refuses only a Claude-only file in `.wibey/agents` and would not notice a stale one (the current set was listed and is correct). Do it in the same guard-file edit as the first step of this slice; if the owner decides against it, record why here.
- [x] Check that the `pf-orchestrator` role and the root `AGENTS.md` delegation text hold for the reduced Code Puppy roster. Checked 2026-12-25: neither file mentions Code Puppy or the Claude-only agents. In Code Puppy the orchestrator cannot delegate commits, pushes, pull requests or cloud operations (`pf-agt-git`, `pf-agt-cloud-operator` and `pf-agt-cloud-auditor` are not generated there); `runtime-boundaries.md` states this and those operations stay with the owner. No role or `AGENTS.md` change made (the orchestrator role is a guard path).
- [x] `sync-agents.py` exits 0 and a second run is clean; hook suite passes; record the result in `docs/agents/hardening-status.md`. The acceptance gate closes the item (no separate close-out slice).

## Validation checklist

- [x] Every claim of enforcement was probed live (owner-run).
- [x] Acceptance criteria 1 to 4 of the brief checked.
- [x] Documentation links and language checks pass.

## Change log

- 2026-12-20: intake draft from the `IMP-054` close-out follow-ups. Product gate: APPROVED WITH CONDITIONS (slice 1 ends in a table and a stop; no new mechanism; `pf-coder` and each read-only agent in the table; live probe for any "enforced"; owner consent to drop an agent; place after `IMP-058` and `IMP-055`). Technical gate: APPROVED WITH CONDITIONS and re-levelled to L (acceptance criteria rewritten as checkable, probes marked [OP], dependencies fixed, orchestrator and `AGENTS.md` delegation check and stale-adapter deletion added, the text-only alternative restated as an owner-accepted residual). All applied.
- 2026-12-20: owner decisions after registration: Project `Queue rank` 7 (directly after `IMP-055`; every item from the old rank 7 moved down by one); no containment now; Code Puppy is a contingency runtime for a Claude Code outage, so its adapters stay available and prepared (see the brief, "Debt with owners").
- 2026-12-22: `IMP-061` was released and handed this item one control (see the slice 2 step "Carried over from `IMP-061`"): the check that the `.wibey/agents` set equals `EXPECTED - CLAUDE_ONLY`. It fits the scope already approved at intake (`sync-agents.py` and stale `.wibey` files) and adds no new mechanism. Agent names in this record predate the `pf-agt-*` rename; the equivalence map is in `.agents/README.md` of `pf-base`.
- 2026-12-23: the owner approved the brief in the conversation (see `Approved:`); the Project Status is set to Approved by `pf-agt-git`; no slice started.
- 2026-12-25: slice 1 table approved by the owner; `scripts/sync-agents.py` opened on the owner's order. Code Puppy 0.1.85 loads project agents only as JSON from `.code_puppy/agents/`, so `.wibey/agents` was never loaded (probe P0: 1 of 11). `sync-agents.py` now generates the 11 JSON adapters and checks both rosters. Only `pf-agt-product-owner` is enforced (tools list, probe P1 with a positive control); the other agents are a text-only residual accepted by the owner, including the orchestrator `invoke_agent` without an allowlist. Two false `SANDBOX INACTIVE` reports of `pf-agt-git` came from the agent misreading the hook rejection; the probes of `pf-agt-git`, `pf-agt-cloud-operator` and `pf-agt-tester` were reworded. Merged: pf-base PR 168 (code, guard files) and pf-improvements PR 239 (slice records); this close-out is a later pull request. Released. Follow-ups: the owner sets the Project Status; optional deletion of the user-level `~/.code_puppy/agents/pf-agt-orchestrator.json` shim.
