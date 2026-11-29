# Investigation: scheduled Cloud Run lifecycle audit

Date: 2026-11-29  
Status: proposed baseline  
Level: L

## Current state

IMP-020 completed the one-time cleanup of legacy Secret Manager resources, retired gateway
Artifact Registry packages, and old no-traffic Cloud Run revisions. Artifact Registry
cleanup policies are now enabled for the three active repositories:

- `pf-svc-reference`;
- `pf-svc-income`;
- `cloud-run-source-deploy`.

The policies delete untagged images older than 30 days and keep six recent versions per
package. They do not provide a Cloud Run revision audit or a human approval workflow.

## Remaining operational gap

Cloud Run revisions accumulate with deployments. A one-time cleanup script can retain six
revisions, but it does not continuously detect:

- revisions with no traffic outside the retention set;
- revisions whose image digest is no longer retained;
- images not referenced by active or approved rollback revisions;
- stale package identities;
- health regressions after a cleanup.

A scheduled job with deletion permissions would create unnecessary blast radius. The safer
pattern is scheduled read-only discovery plus an explicit approval gate.

## Candidate architecture

```text
Cloud Scheduler / scheduled GitHub workflow
                  |
                  v
        read-only audit runner
          |       |       |
          v       v       v
       Cloud Run  Artifact  Gateway health
       revisions  Registry  endpoints
                  |
                  v
        sanitized report + evidence
                  |
                  v
          explicit human approval
                  |
                  v
        separately authorized cleanup
```

The audit runner should use a dedicated identity with only the read permissions required
for Cloud Run, Artifact Registry, and health reporting. The cleanup identity, if ever
introduced, must be separate and activated only for an approved run.

## Constraints

- The project is protected by VPC Service Controls; the runner must execute inside an
  approved perimeter.
- Gateway checks must not require copying API-key values into the audit repository.
- Active traffic and approved rollback revisions are protected resources.
- Artifact Registry native policies remain the primary image cleanup mechanism.
- Scheduled execution should prefer existing free/on-demand tooling over an always-on
  service.

## Evidence requirements

Each report should contain only sanitized metadata:

- audit timestamp and project identifier;
- service/repository names;
- revision/image digest identifiers;
- traffic percentage and age;
- retention classification;
- health status and response code;
- policy/configuration version;
- run identifier and failure reason.

It must never contain secret values, Authorization headers, raw payloads, or credentials.
