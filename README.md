# KnowledgeForge

KnowledgeForge is an AI-powered team knowledge base and RAG platform. It lets an organization create workspaces, upload documents and source archives, process them in background workers, search them with keyword, semantic, or hybrid retrieval, and chat with an assistant that returns citations and confidence scores.

![KnowledgeForge dashboard](docs/assets/screenshots/dashboard.png)

## Product Tour

KnowledgeForge is built for teams that have knowledge spread across documents, repositories, policies, customer notes, runbooks, and research. The app turns those sources into a searchable, chat-ready knowledge layer with organization isolation, background ingestion, citations, provider configuration, and admin visibility.

The core workflow is:

```text
Sign in
  -> create or select a workspace
  -> upload documents or source archives
  -> worker extracts text and chunks content
  -> embeddings are stored in PostgreSQL/PGVector
  -> users search or chat with cited context
  -> admins track usage, activity, billing, and provider settings
```

## Screenshots

### Landing Page

![KnowledgeForge landing page](docs/assets/screenshots/landing.png)

### Dashboard

The dashboard summarizes indexed documents, chunks, active processing jobs, member counts, the ingestion pipeline, and recent activity.

![KnowledgeForge dashboard](docs/assets/screenshots/dashboard.png)

### Document Library

The document library tracks uploaded knowledge, file type, workspace, processing state, chunk counts, and update time.

![KnowledgeForge document library](docs/assets/screenshots/documents.png)

### Upload Flow

Upload supports documents, repositories, code files, structured data, and ZIP archives. Files are accepted quickly, then processed by background workers.

![KnowledgeForge upload flow](docs/assets/screenshots/upload.png)

### Search

Search supports keyword, semantic, and hybrid modes with workspace-aware retrieval and ranked snippets.

![KnowledgeForge search](docs/assets/screenshots/search.png)

### Chat

Chat uses retrieved knowledge context to answer questions with citations and confidence scoring. Streaming chat is supported through server-sent events.

![KnowledgeForge chat](docs/assets/screenshots/chat.png)

### Settings

Settings includes provider/model configuration, secret references, billing plan controls, usage quotas, and security posture.

![KnowledgeForge settings](docs/assets/screenshots/settings.png)

## What It Includes

- Multi-tenant organizations, workspaces, roles, and admin controls.
- Passwordless magic-link authentication with local development fallback.
- Document upload and processing through Redis Queue workers.
- Extraction for PDF, DOCX, TXT, Markdown, CSV, JSON, HTML, code files, ZIP files, and repository exports.
- LlamaIndex chunking, embeddings, PGVector storage, hybrid search, citations, and streaming chat.
- Provider abstraction for OpenAI, Gemini, and Ollama.
- Billing foundation with plans, subscriptions, invoices, usage records, and quota enforcement.
- Provider/model settings UI and API.
- Admin metrics, audit events, Prometheus metrics, Sentry support, Caddy, Grafana, backup scripts, CI, and Docker deployment assets.

## Main Capabilities

### Authentication And Tenancy

KnowledgeForge uses passwordless magic-link authentication. In local development, the login response includes a development login URL so you can test without configuring Resend. In production, Resend sends the login email from a verified sender domain.

Tenancy is organization-first:

- Users belong to organizations through memberships.
- Memberships have roles: owner, admin, or member.
- Workspaces, documents, chunks, embeddings, chats, billing records, provider settings, and audit events are scoped to organizations.
- Route dependencies enforce membership and admin permissions.

### Workspaces

Workspaces are the main way to organize knowledge. Teams can create workspaces for departments, customer portfolios, product areas, engineering repositories, compliance domains, or operations runbooks.

### Ingestion

Uploads are stored first, then processed asynchronously through Redis Queue workers. The ingestion pipeline:

1. Validates upload type and quota.
2. Stores the file locally or in S3-compatible storage.
3. Creates document and version records.
4. Queues worker processing.
5. Extracts text and metadata.
6. Detects language.
7. Chunks content with LlamaIndex.
8. Generates embeddings through the configured provider or deterministic local fallback.
9. Stores vectors in PGVector.
10. Marks the document completed or failed.

Supported input types:

- PDF
- DOCX
- TXT
- Markdown
- CSV
- JSON
- HTML
- Python, TypeScript, JavaScript, and similar code files
- ZIP archives
- Repository-style ZIP exports

### Search And RAG

KnowledgeForge supports three retrieval modes:

- `keyword`: lexical matching over indexed chunks.
- `semantic`: vector similarity search with embeddings.
- `hybrid`: combined keyword and semantic ranking.

Chat uses retrieval-augmented generation:

```text
question
  -> retrieve relevant chunks
  -> assemble context
  -> call OpenAI, Gemini, Ollama, or local fallback
  -> return answer, citations, confidence, and persisted messages
```

### Providers

The backend has provider adapters for:

- OpenAI-compatible APIs
- Gemini
- Ollama
- Deterministic local fallback behavior for development

The settings UI stores provider/model configuration and secret reference names. Actual secret values belong in environment variables or a production secret manager.

### Billing And Quotas

The billing foundation includes:

- Plans
- Subscriptions
- Invoices
- Usage records
- Quota checks

Tracked usage includes documents, storage bytes, embeddings, chat messages, and AI tokens. Upload and chat routes enforce quotas before accepting new work.

### Observability And Operations

Included production operations features:

- `/api/v1/health` liveness endpoint.
- `/api/v1/ready` readiness endpoint for database and Redis.
- `/api/v1/metrics` Prometheus metrics.
- Request counters and latency histograms.
- Redis queue depth gauge.
- Structured logging.
- Sentry initialization.
- Caddy reverse proxy template.
- Prometheus config and alert rules.
- Grafana dashboard seed.
- Backup and release runbooks.
- Docker healthchecks.
- Production preflight validation.

## Repository Layout

```text
KnowledgeForge/
  KnowledgeForge-backend/   FastAPI, SQLAlchemy, Alembic, RQ worker, RAG services
  KnowledgeForge-web/       Vue 3, Vite, Pinia, TailwindCSS UI
  docs/                     Architecture, API, local setup, deployment, security docs
  ops/                      Caddy, Prometheus, Grafana, alerting, backup notes
  scripts/                  Migration, backup, validation, production preflight scripts
  docker-compose.yml        Local production-like stack
  docker-compose.prod.yml   Production ops overlay templates
```

## Runtime Architecture

```text
Browser
  -> Vue 3 frontend
  -> FastAPI API
  -> PostgreSQL 18 + PGVector
  -> Redis Queue
  -> Worker process
  -> Storage provider: local or S3-compatible
  -> AI provider: OpenAI, Gemini, Ollama, or local fallback
```

Backend layers:

- `app/main.py`: creates the FastAPI app, middleware, lifespan, and router mounting.
- `app/api/v1`: HTTP endpoints.
- `app/api/deps.py`: reusable auth and authorization dependencies.
- `app/core`: config, database, middleware, metrics, security, logging.
- `app/models`: SQLAlchemy models and enums.
- `app/schemas`: Pydantic API contracts.
- `app/services`: business logic and integrations.
- `app/workers`: RQ worker task entrypoints.

Frontend layers:

- Vue 3 views for dashboard, workspaces, upload, documents, search, chat, admin, profile, and settings.
- Pinia app store for active organization, workspaces, documents, search, and stats.
- Typed API client with CSRF-aware requests.
- TailwindCSS and local shadcn-style primitives.

## Quick Start With Docker

Requirements:

- Docker and Docker Compose
- Optional for frontend-only local work: Node 24+
- Optional for backend-only local work: Python 3.14+

Start the stack:

```powershell
docker compose up --build -d postgres redis api worker web
docker compose exec -T api alembic upgrade head
```

If PostgreSQL or Redis already use the default host ports:

```powershell
$env:POSTGRES_PORT=15432
$env:REDIS_PORT=16379
docker compose up --build -d postgres redis api worker web
docker compose exec -T api alembic upgrade head
```

Open:

- Web app: http://localhost:5173
- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- Health: http://localhost:8000/api/v1/health
- Readiness: http://localhost:8000/api/v1/ready
- Metrics: http://localhost:8000/api/v1/metrics

Validate everything:

```powershell
.\scripts\validate-stack.ps1
```

The validation script builds the stack, applies migrations, checks readiness, runs backend tests in Python 3.14, builds the frontend, runs unit tests, and runs Playwright e2e tests.

## Local Sign-In

In `APP_ENV=local`, magic-link login returns a development login URL instead of requiring a real email provider. Use the login page, submit an email, then click the local dev login link shown by the UI.

For real email delivery, set `RESEND_API_KEY`, `EMAIL_FROM`, and a verified sender domain.

## Environment Files

Backend examples:

- `KnowledgeForge-backend/.env.example`
- `KnowledgeForge-backend/.env.production.example`

Frontend example:

- `KnowledgeForge-web/.env.production.example`

Production must provide real values for:

- `TOKEN_SECRET`
- `RESEND_API_KEY`
- `OPENAI_API_KEY` or `GEMINI_API_KEY` or `OLLAMA_BASE_URL`
- `S3_BUCKET`, `S3_ACCESS_KEY_ID`, `S3_SECRET_ACCESS_KEY` when using S3 storage
- `STRIPE_SECRET_KEY`
- `SENTRY_DSN`
- `PUBLIC_APP_DOMAIN`
- `WEB_BASE_URL`
- `CORS_ORIGINS`

Run the production preflight before deployment:

```powershell
.\scripts\production-preflight.ps1 -BackendEnvFile KnowledgeForge-backend\.env.production
```

## Deploying

KnowledgeForge can be deployed several ways:

- VPS or single VM: Docker Compose with Caddy, PostgreSQL/PGVector, Redis, API, worker, web, Prometheus, and Grafana.
- AWS: containerize API, worker, and web; use managed PostgreSQL with PGVector support or a PGVector container; use managed Redis or Redis container; store files in S3; route through a load balancer or Caddy.
- Azure: containerize API, worker, and web; use PostgreSQL with vector support or a PGVector container; use Azure Cache for Redis or Redis container; store files in Blob Storage through an S3-compatible gateway or adapt the storage provider.
- Vercel: deploy the Vue frontend to Vercel and deploy the backend, worker, PostgreSQL, Redis, and storage separately on AWS, Azure, a VPS, or another container platform.

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for full deployment runbooks.

## Documentation

- [Product overview](docs/PROJECT_OVERVIEW.md)
- [Local development guide](docs/LOCAL_DEVELOPMENT.md)
- [User guide](docs/USER_GUIDE.md)
- [Deployment guide](docs/DEPLOYMENT.md)
- [FastAPI learning guide](docs/FASTAPI_LEARNING_GUIDE.md)
- [Architecture](docs/ARCHITECTURE.md)
- [API reference](docs/API.md)
- [Database](docs/DATABASE.md)
- [Security review](docs/SECURITY_REVIEW.md)
- [Release runbook](docs/RELEASE_RUNBOOK.md)
- [Roadmap](docs/ROADMAP.md)
- [Progress log](docs/PROGRESS.md)

## Common Commands

Backend:

```powershell
cd KnowledgeForge-backend
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
python worker.py
pytest
ruff check .
```

Frontend:

```powershell
cd KnowledgeForge-web
pnpm install
pnpm dev
pnpm build
pnpm test:unit -- --run
pnpm test:e2e -- --project=chromium
```

Operations:

```powershell
.\scripts\migrate.ps1
.\scripts\backup-postgres.ps1
.\scripts\validate-stack.ps1
.\scripts\production-preflight.ps1 -BackendEnvFile KnowledgeForge-backend\.env.production
```

## Production Checklist

Before a public launch:

- Replace all example secrets.
- Run `scripts/production-preflight.ps1`.
- Apply Alembic migrations.
- Verify `/api/v1/ready`, `/api/v1/metrics`, login, upload, worker ingestion, search, and chat.
- Confirm S3 or local storage persistence.
- Confirm backups and restore procedure.
- Configure Sentry, Prometheus, alert routing, and dashboard access.
- Complete the security review in [docs/SECURITY_REVIEW.md](docs/SECURITY_REVIEW.md).
