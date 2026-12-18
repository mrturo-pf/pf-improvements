# Investigation: cloud read-only agent, plan step 1 live checks

Date: 2026-12-18

Scope: Sanitized results of the read-only live checks of blocking condition 6 of the brief. No identifier of the project, the Neon project, a service account or a token is recorded. No resource was created, changed or enabled by these checks.

How they were run: GCP checks with `gcloud` and the owner's own credentials. Neon checks with SQL against the catalog only (no table was read) through the write-mode Neon MCP connector, which connects as the database owner role. That connector is the path the owner decided on 2026-12-18 to deny for PF agents; it was used here once, for catalog `SELECT` statements, with the owner's order to start step 1.

## Results

| Check | Result | Source |
| --- | --- | --- |
| Postgres version | 18.7 | `server_version` |
| `PUBLIC` can `CREATE` in schema `public` | No. `PUBLIC` holds only `USAGE` on the schema (the PG 15+ default); `CREATE` is held by the schema owner roles only | `has_schema_privilege`, schema ACL |
| Tables with grants to `PUBLIC` (outside system schemas) | None | `information_schema.role_table_grants` |
| Default privileges | Only the Neon-managed ones (`cloud_admin` to `neon_superuser`). No default ACL exists for any `pf_*` role, so a new role gets nothing on future tables by default | `pg_default_acl` |
| Roles and attributes | No superuser among `pf_*` roles. `neondb_owner` (login, the role the Neon MCP connector uses by default) has create-db, create-role and bypass-RLS. No read-only agent role exists yet | `pg_roles` |
| Service-account key policy | Key creation and upload are not blocked by an organization policy, and no key expiry is enforced | `gcloud resource-manager org-policies` (effective) |
| User-managed keys today | One service account with two keys, both disabled on 2026-12-18 (see `IMP-057`); no other service account has user-managed keys | `gcloud iam service-accounts keys list` |
| Log retention | `_Default` bucket 30 days; `_Required` 400 days (locked) | `gcloud logging buckets list` |

## Consequences for the plan

- The `PUBLIC` checks are clean: the Neon read role of slice 2 starts from nothing, and its grants are exactly the ones its script lists. The drift check that no payroll table is granted stays required.
- `neondb_owner` having create-role and bypass-RLS confirms the denial decision for the write-mode connector.
- With `_Default` at 30 days, logs from 2026-12-05 expire about 2027-01-04; keep any evidence still needed before then, or raise the retention (a cost question, not decided).
- Key creation is allowed project-wide. Enforcing the organization policy that blocks key creation is a candidate follow-up of `IMP-057`, not decided here.

## Not checked

- The `pf-db` role scripts and grant matrix were not re-read in this pass (they define what a new role would be granted).
- Whether the project belongs to a Google Cloud organization (an organization-level policy needs one).
