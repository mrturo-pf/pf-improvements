# IMP-019 observation checkpoint — 2026-11-29

## Runtime validation

After the legacy API-key IAM quarantine:

```text
Gateway /reference/health → 200 (three consecutive attempts)
Gateway /income/health    → 200
Gateway protected reference route without key → 401
Gateway protected income route without key    → 401
```

The first reference health attempt timed out transiently; the following three attempts
returned `200`. Direct unauthenticated Cloud Run access was previously confirmed as
`403` for the backend services.

## Logging limitation

A read-only Cloud Logging query for recent `pf-svc-income` errors was blocked by the
project's VPC Service Controls policy. Secret Manager policy verification is blocked by
the same perimeter restriction. These checks must be repeated from an approved perimeter.

## Consumer coverage

Gateway health and no-key rejection are validated. Sheets and Postman consumer flows
were not executed in this checkpoint because their configured consumer key values are
not available to this workspace and must not be requested or copied into evidence.

## Disposition

The four legacy secret resources remain retained. Deletion is not performed until IAM
policy verification and the approved observation/consumer window complete from an
approved perimeter.
