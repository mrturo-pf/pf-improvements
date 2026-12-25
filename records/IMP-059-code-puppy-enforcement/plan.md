# Plan: Code Puppy enforcement of the agent limits

Date: 2026-12-20

Status: intake gates returned 2026-12-20; conditions applied; approved by the owner 2026-12-23 (conversation); slice 1 done (table approved by the owner 2026-12-25); slice 2 implemented 2026-12-25, P1 re-run on the real adapter passed 2026-12-25; pending PR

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

- [ ] The owner opens the guard files. Update `scripts/sync-agents.py` and `.agents/shared/runtime-boundaries.md` per the table; delete any stale `.wibey/agents/*.md`.
- [ ] Carried over from `IMP-061` (owner waiver of tech-lead condition 2, 2026-12-22): add a check to `scripts/sync-agents.py`, or a test, that the `.wibey/agents` file set equals `EXPECTED - CLAUDE_ONLY`, so a leftover or old-name `.wibey` file fails. Today the script refuses only a Claude-only file in `.wibey/agents` and would not notice a stale one (the current set was listed and is correct). Do it in the same guard-file edit as the first step of this slice; if the owner decides against it, record why here.
- [ ] Check that the `pf-orchestrator` role and the root `AGENTS.md` delegation text hold for the reduced Code Puppy roster.
- [ ] `sync-agents.py` exits 0 and a second run is clean; hook suite passes; record the result in `docs/agents/hardening-status.md`. The acceptance gate closes the item (no separate close-out slice).

## Validation checklist

- [ ] Every claim of enforcement was probed live (owner-run).
- [ ] Acceptance criteria 1 to 4 of the brief checked.
- [ ] Documentation links and language checks pass.

## Change log

- 2026-12-20: intake draft from the `IMP-054` close-out follow-ups. Product gate: APPROVED WITH CONDITIONS (slice 1 ends in a table and a stop; no new mechanism; `pf-coder` and each read-only agent in the table; live probe for any "enforced"; owner consent to drop an agent; place after `IMP-058` and `IMP-055`). Technical gate: APPROVED WITH CONDITIONS and re-levelled to L (acceptance criteria rewritten as checkable, probes marked [OP], dependencies fixed, orchestrator and `AGENTS.md` delegation check and stale-adapter deletion added, the text-only alternative restated as an owner-accepted residual). All applied.
- 2026-12-20: owner decisions after registration: Project `Queue rank` 7 (directly after `IMP-055`; every item from the old rank 7 moved down by one); no containment now; Code Puppy is a contingency runtime for a Claude Code outage, so its adapters stay available and prepared (see the brief, "Debt with owners").
- 2026-12-22: `IMP-061` was released and handed this item one control (see the slice 2 step "Carried over from `IMP-061`"): the check that the `.wibey/agents` set equals `EXPECTED - CLAUDE_ONLY`. It fits the scope already approved at intake (`sync-agents.py` and stale `.wibey` files) and adds no new mechanism. Agent names in this record predate the `pf-agt-*` rename; the equivalence map is in `.agents/README.md` of `pf-base`.
- 2026-12-23: the owner approved the brief in the conversation (see `Approved:`); the Project Status is set to Approved by `pf-agt-git`; no slice started.
