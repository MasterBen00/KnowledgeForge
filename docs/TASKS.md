# Tasks

## Completed

- [x] Read product requirements.
- [x] Establish FastAPI application package structure.
- [x] Add SQLAlchemy domain model for organizations, users, workspaces, documents, versions, chunks, embeddings, chat, and audit events.
- [x] Add Alembic configuration and initial schema migration.
- [x] Implement passwordless magic-link request and verification service.
- [x] Implement session cookie creation, lookup, and logout revocation.
- [x] Implement organization membership dependencies and admin enforcement.
- [x] Add REST route modules for auth, organizations, workspaces, documents, chat, search, admin, health, and metrics.
- [x] Replace Vue starter with KnowledgeForge app shell and required pages.
- [x] Add TailwindCSS and shadcn-style local components.
- [x] Add Dockerfiles and Docker Compose.
- [x] Create required documentation set.
- [x] Replace starter e2e assertion with KnowledgeForge landing-page coverage.
- [x] Remove Vue starter views, components, store, logo, and sample unit test.
- [x] Connect frontend login, verify, workspace, upload, document, search, chat, and admin screens to API client methods.
- [x] Add Redis Queue background worker flow for document ingestion.
- [x] Implement text extraction for PDF, DOCX, text, Markdown, CSV, JSON, HTML, code files, ZIP archives, and repository exports.
- [x] Integrate LlamaIndex sentence splitting into the ingestion chunking path.
- [x] Implement provider abstraction for OpenAI, Gemini, and Ollama with local deterministic fallbacks.
- [x] Implement semantic, keyword, and hybrid search over PGVector and trigram-backed chunks.
- [x] Implement streaming chat endpoint and frontend token streaming.
- [x] Add rate limiting, CSRF protection, security headers, production secret validation, file validation, and audit hooks.
- [x] Add real admin metrics for documents, embeddings, storage usage, users, organizations, workspaces, and activity.
- [x] Add S3-compatible storage option.
- [x] Add CI, migration script, backup script, env examples, and expanded tests.
- [x] Add billing plans, subscriptions, invoices, usage records, and quota enforcement.
- [x] Add provider/model settings API and frontend administration UI.
- [x] Add Prometheus, Grafana, Caddy, alerting, backup, release, and production environment templates.
- [x] Add production preflight validation for required secrets and deployment configuration.
- [x] Add real Prometheus HTTP metrics, readiness checks, Redis/API healthchecks, and stack validation wiring.
- [x] Pass backend Ruff checks in CI-compatible Python 3.14 environment.
- [x] Run backend pytest suite in a Python 3.14 Docker runtime.
- [x] Validate Docker stack build, migration, login, upload, worker ingestion, search, chat, health, metrics, and web.
- [x] Verify frontend production build, unit tests, browser e2e, and backend syntax compilation.

## Deployment Inputs

- [ ] Provide real provider keys, Resend domain, S3 bucket, Stripe account, Sentry project, SSL/domain values, backup destination, and production secrets for the target deployment.
- [ ] Perform and sign off the production security review for the target deployment before public launch.
