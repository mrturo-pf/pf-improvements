# AGENTS.md — pf-improvements

Ecosystem rules are defined once in the root
[`AGENTS.md`](https://github.com/mrturo-pf/pf-base/blob/main/AGENTS.md); this file adds
only what is specific to `pf-improvements`.

## Scope

This repository owns the PF ecosystem's improvement investigations, design records,
implementation plans, validation evidence, and generated agent context.

- GitHub Project `PF Ecosystem Improvements` owns current status, categorical
  priority, numeric queue rank, owners, affected repositories, blockers, and
  operational views. The manifest mirrors owner and affected repositories as stable
  metadata.
- GitHub Issues own intake, coordination, dependencies, next actions, resolutions,
  and links to technical evidence.
- This repository owns durable investigations, briefs, recommendations, plans,
  decisions, and sanitized release evidence.
- Service repositories own code and service-specific API, schema, deployment, and
  runtime documentation.

Do not add current task status, priority, or queue rank to repository metadata.
`portfolio-roadmap.md` may state a proposed execution order with its reasons, but the
Project is authoritative; update both together and let the Project win on a difference.

## Architecture

Use one directory per improvement:

```text
records/<ID>-<slug>/
├── investigation.md
├── brief.md
├── recommendation.md
└── plan.md
```

Only create applicable artifacts. A Level L change requires a plan; a Level M change may
carry a short checklist in its recommendation instead (see [`workflow.md`](workflow.md)).
Historical missing metadata must be marked as unknown, not inferred.

The repository also holds `improvements.json` (the manifest validated in CI, with
stable identification metadata only), `index.md`, `generated/`, `portfolio-roadmap.md`,
`scripts/`, and `automation/`. The README describes each one and how to register a new
improvement or change its level.

## Invariants

- Never commit credentials, tokens, connection strings, personal data, health data,
  salaries, payslips, raw production payloads, or unsanitized logs.
- Security, privacy, data-loss, production-safety, and credential findings require
  immediate escalation: report them to the owner at once in the session or channel in
  use, and treat containment as urgent. An Issue never replaces incident response, and
  the Issue must not carry the sensitive detail.
- Preserve stable IDs and artifact history. Do not delete or rewrite historical
  evidence without explicit authorization.

## Validation

Run:

```bash
python3 scripts/validate-improvements.py --write-generated
python3 scripts/validate-improvements.py
```

Keep generated files under `generated/` deterministic and never edit them manually.
Regenerate them locally and commit the result: CI regenerates them and fails on any
difference.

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
