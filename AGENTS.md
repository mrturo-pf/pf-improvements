# AGENTS.md — pf-improvements

Ecosystem rules are defined once in the root
[`AGENTS.md`](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md); this file adds
only what is specific to `pf-improvements`.

## Scope

This repository owns the PF ecosystem's improvement investigations, design records,
implementation plans, validation evidence, and generated agent context.

- GitHub Project `PF Ecosystem Improvements` owns current status, categorical
  priority, numeric queue rank, blockers, and operational views.
- GitHub Issues own intake, coordination, dependencies, next actions, resolutions,
  and links to technical evidence.
- This repository owns durable investigations, briefs, recommendations, plans,
  decisions, and sanitized release evidence.
- Service repositories own code and service-specific API, schema, deployment, and
  runtime documentation.

Do not add current task status, priority, or queue rank to repository metadata.

## Architecture

Use one directory per improvement:

```text
records/<ID>-<slug>/
├── investigation.md
├── brief.md
├── recommendation.md
└── plan.md
```

Only create applicable artifacts. A Level L change requires a plan. Historical
missing metadata must be marked as unknown, not inferred.

## Invariants

- Never commit credentials, tokens, connection strings, personal data, health data,
  salaries, payslips, raw production payloads, or unsanitized logs.
- Security, privacy, data-loss, production-safety, and credential findings require
  immediate escalation; an Issue never replaces incident response.
- Preserve stable IDs and artifact history. Do not delete or rewrite historical
  evidence without explicit authorization.

## Validation

Run:

```bash
python3 scripts/validate-improvements.py --write-generated
python3 scripts/validate-improvements.py
```

Keep generated files under `generated/` deterministic and never edit them manually.

## Workflow

Follow the root [contribution workflow](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md#repository-contribution-workflow),
[shared rules](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md#shared-rules), and
[GitHub and network operations](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md#github-and-network-operations). Required checks:
`Documentation language`, `Improvement metadata validation`, and
`docs-links / Documentation links`. Use concise Markdown and
stable links, and preserve the lifecycle gates in [`workflow.md`](workflow.md).

## References

- [`README.md`](README.md), [`workflow.md`](workflow.md), [`index.md`](index.md), and
  [`portfolio-roadmap.md`](portfolio-roadmap.md).
