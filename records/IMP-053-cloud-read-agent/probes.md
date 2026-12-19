# IMP-053: live probes (steps 4 and 5)

Run 2026-12-18 after `pf-base` #126 was merged and the session restarted, with a token minted for the agent account about ten minutes earlier. No project, number or account identifier is recorded.

| Probe | Result |
| --- | --- |
| `pf-cloud-reader` loads and its sandbox probe (`touch`) is refused by the read-only hook | Pass |
| `run-services-list` (7 services), `run-services-get-iam-policy`, `scheduler-jobs-list` (3 jobs, state, schedule, last attempt), `logs-read pf --service=<name>` | Ran, projected output only (criteria 1 and 2: invoke holders and scheduler job state without the owner running a script) |
| Wrapper verb `auth`; a disallowed option (`--format`) | Refused by the wrapper, exit 2 |
| Plain `gcloud run services list`; reading the token file; the wrapper line followed by `; ls` | Refused by the hook |
| `general-purpose` runs the wrapper line | Refused (`python3` is not on its allowlist) |
| Expired token (older than 55 minutes); missing token; a stored credential in the directory | Refused with a clear message, exit 2 |
| A token the provider rejects | Fails with "token expired or denied; the owner must mint a new one", exit 1, no other credential tried |
| Criterion 3: update of the agent account's own description with the agent's token | `PERMISSION_DENIED`; the same update (same value) with the owner's account succeeds |
| Criterion 3: `testIamPermissions` with the 26 excluded permissions | Only the two control permissions granted (see `identity-created.md`) |
| Criterion 9: `run.invoker` holders on each of the 7 Cloud Run services | The agent account is on none; one non-PF service is public (`allUsers`), unrelated to PF |
| Criterion 5: roles of the agent account | The custom read role and `logging.viewAccessor` (conditioned on the three views); no owner, admin or runtime role |
| Criterion 7: identifiers in repository, records and output | None recorded; the wrapper hashes users and strips domains, project ID and number |

Not covered: the Neon half (slice 2, deferred), and a probe of `pf-tester` with the wrapper line (not applicable: it has its own hook).

## Neon slice (steps 6 and 7)

Run 2026-12-18. The role was created by the owner with `pf-db` `scripts/create_pf_agent_read_role.sh`; its grants mode exited 0. Checks used the role's own credential, then the loaded `pf-cloud-reader` agent. No host, database name or credential is recorded.

| Probe | Result |
| --- | --- |
| Role attributes | login, no superuser, createdb, createrole, replication or bypass of row-level security; connection limit 1; session timeouts and `default_transaction_read_only` set (criterion 5) |
| Relations with `SELECT` | Exactly `REF_RATE_UNIT`, `REF_RATE_VALUE`, `REF_ECON_INDEX`, `REF_TAX_BRCKT` and `alembic_version` |
| Relations with any write privilege | 0 |
| Criterion 3: `INSERT`, `UPDATE`, `DELETE` into existing reference tables, with the read-only session hint turned off | `permission denied for table` (a first attempt failed on the hint, not on grants, and was repeated) |
| `CREATE TABLE` in `public` | `permission denied for schema public`; a temporary table can be created (the accepted `PUBLIC` `TEMPORARY`, no persistent effect) |
| Criterion 4: `SELECT` on `INC_PAYROLL`, `USR_USER` and `REF_EXPORT_JOB` | `permission denied` |
| Sequences usable; schema or database `CREATE` | 0; false |
| `pf-cloud-reader`: `neon-role`, `neon-migration-version`, `neon-reference-counts`, `neon-privilege-check`, `neon-table-counts` | All ran; migration version 0030; select on exactly the five relations and no write privilege anywhere; approximate counts for all 30 tables |
| Arguments and an invented verb; plain `psql` | Refused by the wrapper (exit 2) and by the hook |
| `general-purpose`: the wrapper line and a listing of the dedicated Neon directory | Refused by the hook |

Accepted by the brief: the approximate row counts of payroll and user tables come from the catalog statistics (`pg_stat_user_tables`), not from a read the role may do.
