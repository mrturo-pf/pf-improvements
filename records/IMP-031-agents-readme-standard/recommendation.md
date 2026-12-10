# Recommendation: AGENTS.md and README.md standard

Date: 2026-12-10

Status: proposed; authorization pending

Level: L

Adopt a two-audience documentation standard: `README.md` explains what a repository
is and how a person starts using it; `AGENTS.md` lists the verifiable rules an agent
must follow to change it safely. Ecosystem rules live once in the root `AGENTS.md`
and are linked, not copied.

## Standard

| | `README.md` | `AGENTS.md` |
| --- | --- | --- |
| Question answered | What is this and how do I use it? | How do I change this without breaking anything? |
| Content | Purpose, quick start, links to `docs/` | Boundaries, invariants, exact commands, prohibitions |
| Style | Explanatory prose | Short imperative rules, each verifiable by a command, path, or threshold |
| Target size | 30–100 lines | 60–150 lines; detail moves to `docs/` |

### Local `AGENTS.md` sections

```text
# AGENTS.md — <repository>
## Scope          owned responsibilities and explicit non-ownership
## Architecture   layers and dependency direction
## Invariants     rules that must never be violated
## Contracts      API, X-Request-ID, gateway, database identity (link to root)
## Development    exact setup, test, and lint commands
## Validation     checks required before work is considered done
## Workflow       one or two lines plus a link to the root workflow
## References     docs/*.md
```

Sections that do not apply are omitted rather than left empty.

### Local `README.md` sections

```text
# <repository>
## Overview
## Quick start
## Contribution workflow   one line plus a link
## Documentation
```

### Single-source rule

Shared GitHub operations, post-push monitoring, network resilience, financial
precision, request correlation, gateway entry point, and database runtime identity
are stated in full only in the root `AGENTS.md`. Local files keep one sentence with
any repository-specific detail and a link to the root section.

### Environment neutrality

Versioned documentation refers to "the approved local proxy-reset helper" without a
home-directory path or shell alias. Employer-internal package mirrors move to ignored
user-level configuration. Example values use placeholders.

### Drift detection

Add an advisory Markdown check for broken relative links and local-environment
patterns (home-directory paths, personal aliases, internal hosts). Promote it to a
required check after one clean cycle. If `IMP-028` is approved first, implement it
there as a policy rule instead of a standalone script.

## Alternatives considered

- **Keep duplicated copies and fix them manually.** Rejected: this already drifted.
- **Generate local `AGENTS.md` sections from the root.** Rejected for now: adds
  tooling and a build step for documentation; reconsider if drift persists.
- **Single ecosystem `AGENTS.md` only.** Rejected: independent repositories are
  checked out and used alone, so each needs local guidance.

## Cost and operational impact

No cloud cost or runtime change. CI adds a short Markdown check per pull request.

## Related improvements

- `IMP-027` service catalog and ownership: ownership data the documentation links to.
- `IMP-028` policy as code: candidate home for the drift check.
