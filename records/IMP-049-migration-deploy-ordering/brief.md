# Brief: migration and deploy ordering

Date: 2026-12-12

Status: proposed; registered after the intake review of 2026-12-12 (product review and technical review); needs its own recommendation

Level: L

Type: reliability

Scope: Guarantee that a database migration is applied before a service that needs it receives traffic, and decide whether `migrate` needs a protected environment.

## Objective

When a schema change and a service change merge together, no service revision receives traffic before the migration it needs has been applied and verified. The production migration path has an explicit, deliberate gate.

## Non-objectives

- Changing the schema or the migrations themselves.
- Amendment 1 (2026-12-28): downgrade safety, the disposable downgrade check in `pf-db` PR CI, and the `pf-db` documentation of the production path (GitHub Actions `migrate` job to Neon) (`IMP-044`). This item adds the ordering rule and its enforcement to that text.
- Removing repeated validation from the `pf-db` workflow (`IMP-047`).
- Changing the service deploy pipeline beyond the check needed here, and any new infrastructure.

## Affected repositories

`pf-db`; the shared deploy workflow in `pf-svc-common` and the service callers (`pf-svc-reference`, `pf-svc-income`, `pf-svc-user`) only if the recommendation needs a check there.

## Current behavior

- **Verified in the code (read-only review, 2026-12-12):** the `pf-db` `migrate` job applies `alembic upgrade head` to the production database on push to `main` (`modules/pf-db/.github/workflows/deploy.yml`, job `migrate`, step "Run migrations"; line numbers moved on 2026-12-28) and the service deploys are separate workflows on the same merge, with no `needs` or migration-head check between them. The only mention of migrations in `deploy-reusable.yml` is a comment (`:377`). Whether a service could receive traffic before its migration is inferred, not tested.
- The `migrate` job has no `environment:` key (`deploy.yml`, job `migrate`), while the service deploy job uses `environment: GCP` (`deploy-reusable.yml:388`). Whether any protection applies cannot be read from the repository.

## Constraints

- The ecosystem rule is that migrations apply before a service receives traffic.
- A protected environment adds a click to every schema change. Schema changes are rare; the owner is the only user, so a self-approval protects little. The valuable part of an environment is restricting deployment branches to `main` and scoping the secrets; manual approval is optional and is decided in the recommendation.
- Never run a downgrade or a test against production.

## Acceptance criteria

1. The recommendation chooses how ordering is enforced (for example a migration-head check in the service deploy, or a dependency between workflows) and states its failure behavior.
2. A demonstration, without touching production, shows a service deploy that does not proceed when the migration it needs is missing.
3. The decision on a protected environment for `migrate` is recorded: branch restriction, optional approval, and the secrets scoped to it.
4. Amendment 1 (2026-12-28): the `pf-db` `AGENTS.md` and CI docs state the ordering rule and how it is enforced, on top of the path text written by `IMP-044`.

Discovered in: the portfolio review of GitHub Actions workflows, 2026-12-12 (`IMP-047` intake).
