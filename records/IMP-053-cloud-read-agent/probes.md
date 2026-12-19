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
