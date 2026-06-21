# Release Runbook

1. Confirm CI is green.
2. Run `scripts/production-preflight.ps1` against the deployment env file.
3. Review Alembic migrations.
4. Build images.
5. Run `scripts/validate-stack.ps1` in staging.
6. Apply database migrations.
7. Deploy API, worker, then web.
8. Verify `/api/v1/health`, `/api/v1/ready`, `/api/v1/metrics`, login, upload, search, and chat.
9. Monitor Sentry and Prometheus for 30 minutes.
10. Confirm backup job completed after release.
