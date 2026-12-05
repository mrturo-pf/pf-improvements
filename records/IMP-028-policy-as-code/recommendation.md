# Recommendation: PF policy as code

Date: 2026-12-04  
Status: proposed; authorization pending  
Level: L

Implement turn cross-repository architecture, security, cost, and release rules into executable policy checks. through small, declarative, versioned configuration and reviewed automation. Use explicit allowlists, least-privilege identities, immutable references, dry-run/plan output, and Pull Requests for repository-file changes. Keep application code, database behavior, cloud resources, and service contracts in their owning repositories.

Do not apply changes to production until existing state is imported, a non-production rollout succeeds, and an explicit approval gate is recorded.
