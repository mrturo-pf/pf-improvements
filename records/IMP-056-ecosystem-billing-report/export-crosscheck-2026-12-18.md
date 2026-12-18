# IMP-056 evidence: email figures against the billing export (2026-12-18)

Scope: read-only cross-check of the report email of 2026-12-18 (run at 04:30 UTC) against the
Cloud Billing export, run the same morning with the owner's own credentials through `bq`.
No resource was created or changed. The project and table identifiers are not recorded here.

## Method

- Days in `America/Santiago`, net cost = `cost` plus the sum of `credits.amount`, currency CLP,
  partition filter on `_PARTITIONTIME` (backfill-safe), whole pesos rounded per figure.
- Periods as in the email: settled day 2026-12-15, yesterday 2026-12-17 (provisional), week
  2026-12-14 to 2026-12-17, month 2026-12-01 to 2026-12-17.

## Export state

Usage days present up to 2026-12-18 (partial); last export time 2026-12-18 08:52 UTC. The
backfill reached the current date, so the stale-export label did not fire (subject
`[critical]`, no `[stale]`).

## Result

| Period | Email | Export later that day | Difference |
| --- | --- | --- | --- |
| Settled day 2026-12-15 | 1,672 | 1,672 | 0 |
| Yesterday 2026-12-17 (provisional) | 70 | 90 | +20 |
| Week to date | 4,312 | 4,331 | +19 |
| Month to date | 15,985 | 16,005 | +20 |

- Settled day: total and every service match (Cloud Run 1,631, Artifact Registry 33,
  Secret Manager 9, the rest 0).
- The differences in the other rows equal the growth of 2026-12-17 (+20, with a rounding of
  1 in the week). That day was still loading after the email (last export 08:44 UTC) and is
  provisional by definition. Earlier days did not change.
- The `[critical]` is genuine: month to date exceeds the 15,000 threshold, with or without the
  provisional day (15,915 without it in the email's figures).
- Cloud Run fell from 1,631 CLP (2026-12-15) to 48 CLP (2026-12-17 in the email), consistent
  with the hourly cadence change.

## Criterion status

- Criterion 1: met for a known settled day with per-service totals against real data. Not
  shown: a day with no rows (needs the controlled run with a known-day dataset).
- Not covered here: criteria 2 and 3 negative cases, criterion 11 (7-day cost), the
  acceptance gates.

## Limits

The email was read from screenshots (top to bottom, one pass). The comparison covers service
totals; it does not check the HTML escaping or the layout.
