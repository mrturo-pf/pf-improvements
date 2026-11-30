# IMP-020 Apps Script log analysis — 2026-11-30

## Observed execution

The Apps Script `updateExchangeRates` execution completed in approximately five seconds
and logged:

```text
DriveFileId present
Exception while triggering the export: Attribute provided with invalid value: Header:null
CSV parsed: 469 lines including header
Detected headers: [series_type, code, period_date, value]
Loaded 29804 existing rows from VALUES
VALUES: no updates or inserts needed
API: Connection Error
```

## Root cause

The Apps Script export client reads the `PF_SVC_API_KEY` Script Property and sends it as
an HTTP header. The error `Header:null` indicates that the Script Property is absent or
null in the remote Apps Script project. This is not a Cloud Run or Secret Manager
resource-name problem.

The existing `DriveFileId` and CSV are readable. The export trigger failed before the
new export, but the function continued by consuming the existing Drive CSV. Therefore
the run completed with zero updates and zero inserts without proving that the current
PF data export succeeded.

## Required operator action

Set the remote Apps Script project property:

```text
PF_SVC_API_KEY = the current approved API Gateway consumer key
```

Use the Apps Script project settings/UI or an approved secure property-management path;
never commit or print the value. Then rerun `updateExchangeRates` and confirm the log
contains a successful non-2xx-free export response, not merely `CSV parsed`.

## Code-quality follow-up

The current function intentionally treats the export trigger as best-effort and reads the
last Drive CSV after an API failure. A separate improvement should consider fail-closed
behavior or an explicit stale-data warning so a successful-looking run cannot hide an
export authentication failure.
