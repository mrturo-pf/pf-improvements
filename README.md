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

Some historical improvements legitimately contain only the artifacts that existed
in their source repository. Missing historical metadata is marked explicitly rather
than inferred.

## Validation and generated context

```bash
python3 scripts/validate-improvements.py --write-generated
python3 scripts/validate-improvements.py
```

Generated outputs live under `generated/` and are produced by GitHub Actions. Do
not edit them manually.

## Dependency roadmap

Technical sequencing and rationale for related improvements are documented in
[`portfolio-roadmap.md`](portfolio-roadmap.md). The GitHub Project remains the
source of truth for live status, priority, queue rank, owners, and blockers; the
roadmap does not replace Issues or Project fields.

## Using agents in the workflow

Project subagents are defined in
[`pf-base/.claude/agents/`](https://github.com/mrturo-pf/pf-base/tree/main/.claude/agents)
and are available when Claude Code runs from the `pf` workspace. Their rules are in
the root [`AGENTS.md`](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md#agent-delegation);
the lifecycle gates stay in [`workflow.md`](workflow.md).

| Workflow step | Agent | Role |
| --- | --- | --- |
| Investigation | `pf-reader` | Locate and trace real routes, schemas, consumers, and workflows. Evidence before design. |
| Brief | `pf-thinker` (draft), you (freeze) | Turn the investigation into objectives, constraints, and observable acceptance criteria. |
| Recommendation | `pf-thinker` | Compare at most two or three options, recommend one, define the contract and rollout order. |
| Decision gate (M and L) | `pf-product-owner`, then `pf-tech-lead`, then you | Product verdict on value, scope, priority, cost, and acceptance criteria; then technical verdict on architecture, security, data, reliability, validation, and rollout. You record the approval. |
| Plan | `pf-thinker` | Ordered steps per repository, each small enough for one `pf-coder` run. |
| Implementation | `pf-tester` then `pf-coder` | Contract or acceptance test first, then one `pf-coder` per repository, schema first. |
| Validation and release | `pf-reviewer` | Independent review of each diff against the plan and ecosystem rules. |
| Acceptance (M and L) | `pf-tech-lead`, then `pf-product-owner`, then you | Technical acceptance (evidence, quality gates, rollout, rollback), then confirmation that the delivered result meets the brief, before `released` or `closed`. |

### By change size

| Level | Agents |
| --- | --- |
| S | `pf-coder`, then `pf-reviewer` if the change is not trivial |
| M | `pf-thinker` for the recommendation, `pf-product-owner` and `pf-tech-lead` at both gates, `pf-coder`, `pf-reviewer` |
| L | The full table above; `pf-reader` first when there is uncertainty |

### Boundaries

- Agents produce drafts of artifacts; the brief is frozen and every decision gate
  is approved by you, not by an agent.
- Findings and deviations discovered during implementation go in the plan's dated
  change log, not in the recommendation.
- Agents never commit, push, or create issues without an explicit command, and they
  do not assume results from GCP or Neon: use the scripts described in `workflow.md`.
- This repository is public: briefs for agents and anything they write here must be
  sanitized (no credentials, personal data, payslips, or raw production payloads).

## Intake

Create a GitHub Issue using the `Ecosystem improvement` template, add it to the
`PF Ecosystem Improvements` Project, and create the applicable artifacts here after
authorization. Do not create a second Markdown intake register.

All content in this public repository must be sanitized. Never commit credentials,
tokens, connection strings, raw production payloads, personal data, health data,
salaries, payslips, or unsanitized operational evidence.
