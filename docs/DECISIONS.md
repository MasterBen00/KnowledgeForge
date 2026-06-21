# Decisions

## Completed Decisions

- Use an organization-first tenancy model with workspace isolation below organizations.
- Use passwordless-only login. No password columns or password reset flows exist.
- Store magic-link and session tokens hashed with HMAC-SHA256.
- Bootstrap a first organization from a new user's email domain in local/default onboarding.
- Use Redis Queue for document processing jobs because it is simple, Python-native, and already compatible with the Redis deployment.
- Implement local and S3-compatible storage in one storage service while keeping local storage as the default.
- Keep RAG provider clients behind service abstractions for OpenAI, Gemini, and Ollama, with deterministic local fallbacks for development.
- Use PostgreSQL 18 with PGVector and `pg_trgm` as the first search/indexing platform.
- Build shadcn-style Vue primitives locally instead of depending on generated component code.
- Use the maintained `@lucide/vue` package for Vue iconography.
- Use Docker Compose as the default production-like developer environment.
- Use GitHub Actions for CI with frontend build/tests and backend migration/lint/test checks.
- Implement billing and quota enforcement in the application database first, with Stripe dependency available for payment integration.
- Store provider/model settings per organization or workspace while keeping provider secrets in deployment-managed environment variables or external secret stores.
- Ship Prometheus, Grafana, Caddy, backup, and release-runbook assets as deployment templates rather than hard-coding an infrastructure vendor.

## Deferred Decisions

- Exact S3-compatible storage vendor and bucket lifecycle policy are deployment selections.
- Final launch security review owner is a deployment selection; the checklist is tracked in `docs/SECURITY_REVIEW.md`.
