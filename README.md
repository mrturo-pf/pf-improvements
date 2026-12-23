# PF Improvements

Central repository for PF ecosystem improvement investigations, decisions, plans,
and durable coordination artifacts.

## Sources of truth

- **GitHub Issues:** intake, coordination, dependencies, next actions, resolutions,
  and links to technical evidence.
- **GitHub Project:** current status, categorical priority, numeric queue rank,
  owners, affected repositories, blockers, and operational views.
- **This repository:** investigations, briefs, recommendations, plans, decisions,
  validation evidence, and generated agent context.
- **Service repositories:** implementation, API, schema, deployment, and runtime
  documentation owned by each service.

The repository intentionally does not store current task status, priority, or queue
rank as editable task state.

## Layout

Each improvement has one directory under `records/`:

```text
records/<ID>-<slug>/
├── investigation.md
├── brief.md
├── recommendation.md
└── plan.md
```

Besides `records/`, the repository holds:

- `improvements.json`: the validated manifest with each improvement's stable
  identification metadata (ID, slug, level, type, owner, affected repositories, links).
  It never holds status, priority, or rank.
- `index.md`: the navigation catalog of artifacts.
- `generated/`: derived agent context and dashboard.
- `portfolio-roadmap.md`: dependency rationale and proposed execution order.
- `scripts/` and `automation/`: validation and operational tooling.
- `MIGRATION.md`: the record of the tracking migration (historical).

Some historical improvements legitimately contain only the artifacts that existed
in their source repository. Missing historical metadata is marked explicitly rather
than inferred.

## Validation and generated context

```bash
python3 scripts/validate-improvements.py --write-generated
python3 scripts/validate-improvements.py
```

Generated outputs live under `generated/`. The contributor regenerates them with the
command above and commits the result; the `Improvement metadata validation` check
regenerates them in CI and fails if the committed files differ. Do not edit them
manually.

## Local backlog view

[`backlog/`](backlog) builds a local HTML page of the pending improvements and their
dependencies from a GitHub Project export. The generator and its templates are tracked;
the files that hold issue data are git-ignored. See
[`backlog/README.md`](backlog/README.md) for the files, the requirements and how to
generate the page.

## Dependency roadmap

Technical sequencing and rationale for related improvements are documented in
[`portfolio-roadmap.md`](portfolio-roadmap.md). Its execution order is a proposal with
its reasons. The GitHub Project is the source of truth for live status, priority,
queue rank, owners, and blockers; when the roadmap and the Project differ, the Project
wins, and the roadmap is updated in the same change that updates the Project rank.

The Project, the roadmap and the [local backlog view](#local-backlog-view) must always be
consistent and reflect the real state of the pending improvements. After any Project
change, update the roadmap in the same change, regenerate the view and compare the
three; the checklist is in [`AGENTS.md`](AGENTS.md#keep-the-project-the-roadmap-and-the-backlog-view-consistent).

## Using agents in the workflow

All agent work is coordinated by [`pf-agt-orchestrator`](https://github.com/mrturo-pf/pf-base/blob/main/.agents/roles/pf-agt-orchestrator.md), the single role this
repository refers to. Start the active agent runtime from the `pf` workspace and select
its `pf-agt-orchestrator` adapter; it owns the roles per workflow step, the order of the
product and technical reviews, the change levels (S, M, L), the light checks for lower
levels, the loops for design and code exploration, and the stop rules. The lifecycle gates
stay in [`workflow.md`](workflow.md).

| Workflow step | Run by | Result |
| --- | --- | --- |
| Intake (every new improvement) | `pf-agt-orchestrator`, then you | Task defined: scope, level, acceptance criteria, dependencies, and its Queue rank and roadmap position. You approve before the Issue is created. |
| Investigation | `pf-agt-orchestrator` | Real routes, schemas, consumers, and workflows located and traced. Evidence before design. |
| Brief | `pf-agt-orchestrator` (draft), you (freeze) | Objectives, constraints, and observable acceptance criteria. |
| Recommendation | `pf-agt-orchestrator` | At most two or three options compared, one recommended, contract and rollout order defined. |
| Decision gate (M and L) | `pf-agt-orchestrator`, then you | Product verdict, then technical verdict. You record the approval. |
| Plan | `pf-agt-orchestrator` | Ordered steps per repository, each small enough for one implementation run. |
| Implementation | `pf-agt-orchestrator` | Contract or acceptance test first, then one implementation per repository, schema first. |
| Validation and release | `pf-agt-orchestrator` | Independent review of each diff against the plan and ecosystem rules. |
| Acceptance (M and L) | `pf-agt-orchestrator`, then you | Technical acceptance, then confirmation that the delivered result meets the brief, before `released` or `closed`. |

The detailed roles, verdict formats, and handoffs are defined only in `pf-agt-orchestrator`.

### Boundaries

- Agents produce drafts of artifacts; the brief is frozen and every decision gate
  is approved by you, not by an agent.
- Findings and deviations discovered during implementation go in the plan's dated
  change log, not in the recommendation.
- Agents never commit, push, or create issues without an explicit command, and they
  do not assume results from GCP or Neon: use the scripts described in `workflow.md`.
- This repository is public: briefs for agents and anything they write here must be
  sanitized; see the invariants in [`AGENTS.md`](AGENTS.md#invariants).

## Intake

Every improvement registered here, at any level, goes through an intake review before its
Issue is created. Work done as routine, without registering an improvement, does not.
Do not create a second Markdown intake register.

### Registering a new improvement

1. Run the **intake review** through `pf-agt-orchestrator`: the product and technical roles define the
   task together, one after the other and never in parallel, asking for design depth or code
   exploration when they need it. They always propose its Queue rank and its position in
   `portfolio-roadmap.md`, with the reason and what it displaces. You approve the proposal;
   that is the authorization to continue.
2. Take the next free ID (`IMP-<n+1>` after the highest in `index.md`) and a stable slug.
3. Create the Issue from the `Ecosystem improvement` template and add it to the
   `PF Ecosystem Improvements` Project; fill the Project fields `Improvement ID`, `Slug`,
   `Owner`, `Affected repositories`, `Canonical plan`, `Last verified`, `Status`,
   `Priority`, `Size`, `Work type`, `Blocking scope`, and `Queue rank`.
4. Create the artifacts that apply at this stage under `records/<ID>-<slug>/`, normally a
   brief and a plan; the others (investigation, recommendation) are added as the
   lifecycle in [`workflow.md`](workflow.md) advances.
5. Add the entry to `improvements.json` and `index.md`, run both validation commands,
   and commit the regenerated `generated/` files. Set the approved `Queue rank` in the
   Project and the approved position in `portfolio-roadmap.md` in the same change.

### Changing the level

When a change turns out to be a higher level (for example a Level S change that crosses
a contract or a destructive operation), update the `Level` line of its artifacts (a
frozen brief gets a dated amendment), the manifest, the Issue's `Level` line, and the
Project `Size`, then regenerate. Record the reason in the plan's change log.

### Who holds which field

Stable identification (ID, slug, level, type, owner, affected repositories) lives in the
manifest and is mirrored into the Issue and the Project fields; a change to one is made
in all three in the same change. Live state (status, priority, queue rank, blockers)
lives only in the Project and the Issue, never in the repository.
