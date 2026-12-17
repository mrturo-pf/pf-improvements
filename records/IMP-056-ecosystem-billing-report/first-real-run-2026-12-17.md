# IMP-056 first real runs, 2026-12-17

Sanitized evidence: no addresses, recipients or account values.

Both runs were started with a manual run of the Cloud Scheduler job, the same path as the daily 04:30 UTC run, so each also ran the Todoist call, `reference/sync` and the runner summary email.

| Run | Time (UTC) | Chain | Result |
| --- | --- | --- | --- |
| 1 | 17:44 | scheduler, runner, gateway, proxy (`outcome=allowed`, `reason_code=granted`), `pf-ops-billing` | 503 `report_failed reason=config_unavailable`, preceded by `config_read_failed error_type=HTTPError`; no email; the runner answered 500 |
| 2 | 17:49 | same | 200; `bigquery_done bytes_billed=10485760`; `report_sent services=12 alerts=0 critical=0 lag_hours=282`; the runner answered 200 |

Cause of run 1: the project binding of `roles/parametermanager.parameterViewer` for the billing runtime account had the condition `resource.name.startsWith('projects/<number>/...')` only; the service calls the API with the project ID. The condition now accepts both forms and stays limited to the one parameter. The previous project policy was saved locally before the change.

Verified for the first time in production: the SQL against the billing export, the Parameter Manager reader, the IAM condition, and the SMTP send. The email itself was not checked by Claude Code.

Observation: `lag_hours=282`: the export data is about 12 days old, so there was no settled day to compare against and no alert was possible.
