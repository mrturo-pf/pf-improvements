# IMP-043 live comparison (slice 4), 2026-12-16

Sanitized evidence: only the commit, the date and exit codes. No configuration names, addresses, audiences, or account values.

- Comparator: `pf-svc-common` `main` at `0e4262f` (pull request 82), run as `python3 -I scripts/gateway_route_drift.py compare`.
- Source: read-only `gcloud api-gateway` listing of the gateway and `api-configs describe --view=FULL` of the active configuration. Nothing was created, updated or deleted.

| Check | Exit | Result |
| --- | --- | --- |
| Checked-in route map against the active configuration | 0 | `operations=57 differences=0` |
| Local copy with one deadline changed | 1 | one `differs ... deadline` line |
| Local copy with one operation removed | 1 | one `only-in-live` line |
| Local copy with one deadline removed | 1 | one `differs ... deadline missing-in-repo` line |
| Local copy with one operation's security changed | 1 | one `differs ... security` line |
| Wrong expected service account | 1 | `differs config gatewayServiceAccount` |

Findings:
- The strict base64 decode accepts the real `contents`; the full view returns `gatewayServiceAccount`.
- The expected service account for the exit 0 run was read from the configuration under test, so that line is true by construction. The independent value (owner-held file or IAM) is checked once by the owner (trust-on-first-use baseline).
- Not verified here: the write-side `gcloud` flags (`create`, `gateways update`, rollback), the configuration quota and its storage cost.
