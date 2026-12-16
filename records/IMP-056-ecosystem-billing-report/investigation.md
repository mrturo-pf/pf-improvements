# Investigation: ecosystem billing report

Date: 2026-12-16

Status: partial; the checks that need December export data, the runner branch protection and the Parameter Manager permissions are still open

Level: L

Scope: Sanitized results of the read-only checks that the plan's step 1 lists, run on 2026-12-16 with the owner's own credentials through the `bq` and `gcloud` clients. No identifier of the billing account, the project or the export table is recorded here. No resource was created, changed or enabled.

Related artifacts: `brief.md`; `plan.md`; `recommendation.md`

Approved: n/a

Superseded-by: none

## Results

| Check | Result | Verified how |
| --- | --- | --- |
| Export table columns | `cost` and `credits.amount` are `FLOAT`; `currency` is a string; `usage_start_time` and `export_time` are timestamps; `service`, `project` and `invoice` are records; `credits` is repeated; `cost_type` is a string | `bq show` |
| Partitioning | By day, ingestion-time (no partition field is set, so the partition column is `_PARTITIONTIME`). In the existing rows the partition date is the export date, up to 2 days after the usage day, except that the first partition (2026-11-01) also holds usage from 2026-10-01 | `bq show`, aggregate query |
| Table age | The table was created on 2026-12-16 at about 15:30 UTC (when the export was enabled) and last modified the same day at about 19:05 UTC; 574 rows in total | `bq show` |
| Currency | One value only: `CLP` (574 rows) | Aggregate query, bounded to 100 MB |
| Data range (checked twice, hours apart) | Usage from 2026-10-01 to 2026-11-05; `export_time` from 2026-11-01 to 2026-11-05; no row with usage on or after 2026-12-01 | Aggregate queries |
| Export delay | Not measurable: the current month has no rows | Follows from the range |
| Parameter Manager API | Already enabled in the project | `gcloud services list` |
| Parameter Manager price | Free tier of 6 parameter versions and 10,000 access operations a month per billing account; about 0.10 USD per version per month and 0.06 USD per 10,000 accesses beyond; management operations free. The source is ambiguous on when the version price applies | Public pricing page (Secret Manager and Parameter Manager pricing) |
| Parameter Manager role names, resource-level IAM, a "latest" alias | Not checked | Open |
| Organization | The project has no parent organization or folder, so a VPC Service Controls perimeter cannot apply (inferred: perimeters belong to an organization) | `gcloud projects describe`, `gcloud organizations list` |
| Secret Manager | 4 secrets (versions not counted) | `gcloud secrets list` |
| Cloud Scheduler | 4 jobs (3 in one region, 1 in another), above the 3 free jobs; this item adds none | `gcloud scheduler jobs list` |
| Runner Scheduler retry | `retryCount` 1, `attemptDeadline` 300 s, daily at 04:30 UTC | `gcloud scheduler jobs describe` |
| Runner `main` branch protection | Not checked | Open |

## Export loading rate (2026-12-16)

| Reading (UTC) | Rows | Latest usage day | Table last modified |
| --- | --- | --- | --- |
| About 20:15 | 574 | 2026-11-05 | About 19:05 |
| About 21:37 | 856 | 2026-11-07 | About 21:21 |

The history loads forward in order, about two usage days in roughly two hours (a two-point estimate, so it can change). About 39 days remain to reach the current date. Rows keep their historical `export_time` (for example a 2026-11-07 export time on 2026-11-07 usage), so the maximum `export_time` shows the 7th of November today and does not measure the real load delay until current data arrives. The stale-export rule of the recommendation (watermark older than 48 hours) fires correctly in this phase. Not confirmed: that the load continues past 2026-11-07 up to today, and that it stays stable once it reaches December. Next reading: 2026-12-17.

## Findings

1. The export is not empty and not retroactive in the way the brief assumed: it holds earlier months and nothing from the current one. Likely cause (inferred; the loading rate above supports it): the export was enabled today, the table is only hours old, and Google loads the history in pieces, so December has not arrived yet. This is consistent with the first partition holding usage from a month earlier. It is not yet evidence of a fault. Recheck in 24 to 48 hours; if December is still missing, review the export configuration in the console (the setup is not visible through the command-line tools used here). Owner decision of 2026-12-16: if the data is still missing on 2026-12-23, ship with the "no settled day" label, and investigate in parallel.
2. Money columns are `FLOAT`, so the cast to `NUMERIC` in SQL is required (recommendation, section 6).
3. The `IMP-020` decision records that the project "uses VPC Service Controls". The project has no parent organization, so that statement needs a dated correction after checking where it came from. It is not applicable to this item.
4. The Parameter Manager cost is zero for the planned use.

## Open

- Delay of the export (needs at least 7 days of current data).
- Parameter Manager role names and whether a resource-level grant exists.
- Partition filter safety: backfilled rows can land in a partition later than their usage day (the 2026-11-01 partition holds usage from 2026-10-01), so the lower bound of the partition filter needs a margin or a test against a backfill.
- Runner `main` branch protection (the owner agreed on 2026-12-16 to protect it; confirmation pending).
