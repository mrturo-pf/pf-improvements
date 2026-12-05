# Recommendation: service catalog and ownership

Date: 2026-12-04  
Status: proposed; authorization pending  
Level: L

Implement create a sanitized operational catalog linking pf repositories, services, resources, owners, dependencies, and runbooks. through small, declarative, versioned configuration and reviewed automation. Use explicit allowlists, least-privilege identities, immutable references, dry-run/plan output, and Pull Requests for repository-file changes. Keep application code, database behavior, cloud resources, and service contracts in their owning repositories.

Do not apply changes to production until existing state is imported, a non-production rollout succeeds, and an explicit approval gate is recorded.
