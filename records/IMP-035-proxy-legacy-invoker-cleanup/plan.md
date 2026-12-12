# Plan: proxy legacy invoker cleanup

Date: 2026-12-11

Status: not started; provisional until the recommendation is approved

Level: M

## Slices

- [ ] Re-verify that no API Gateway config, Cloud Run service or job, Scheduler job, or workflow uses `pf-api-gateway`.
- [ ] Revoke the binding on the proxy service (authorized operator step) and export the policy before and after.
- [ ] Verify the gateway unauthenticated and with an authenticated request.
- [ ] Publish sanitized evidence and update the coordination Issue.
