# Recommendation: release and environment promotion

Date: 2026-12-04  
Status: proposed; authorization pending  
Level: L

Implement define cross-repository promotion, compatibility gates, deployed-version evidence, and rollback for pf environments. through small, declarative, versioned configuration and reviewed automation. Use explicit allowlists, least-privilege identities, immutable references, dry-run/plan output, and Pull Requests for repository-file changes. Keep application code, database behavior, cloud resources, and service contracts in their owning repositories.

Do not apply changes to production until existing state is imported, a non-production rollout succeeds, and an explicit approval gate is recorded.
