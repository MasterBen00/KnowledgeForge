# Setup

For the fuller local development walkthrough, see [Local Development](LOCAL_DEVELOPMENT.md).
For production deployment options, see [Deployment Guide](DEPLOYMENT.md).

## Requirements

- Docker and Docker Compose
- Node 24+ for local frontend development
- Python 3.14+ for local backend development
- PostgreSQL 18 with PGVector for non-Docker deployments

## Docker

```bash
docker compose up --build
```

If local PostgreSQL or Redis already use the default ports:

```powershell
$env:POSTGRES_PORT=15432
$env:REDIS_PORT=16379
docker compose up --build
```

Services:

- Web: `http://localhost:5173`
- API: `http://localhost:8000`
- Swagger: `http://localhost:8000/docs`
- Health: `http://localhost:8000/api/v1/health`
- Readiness: `http://localhost:8000/api/v1/ready`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

The Compose stack also starts a background worker that consumes the `knowledgeforge` Redis Queue.

PostgreSQL 18 stores data below a major-versioned directory, so the Compose volume mounts at `/var/lib/postgresql`.

## Backend Local

```bash
cd KnowledgeForge-backend
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

Worker:

```bash
cd KnowledgeForge-backend
python worker.py
```

## Frontend Local

```bash
cd KnowledgeForge-web
pnpm install
pnpm dev
```

## Environment

Backend variables:

- `DATABASE_URL`
- `REDIS_URL`
- `WEB_BASE_URL`
- `CORS_ORIGINS`
- `TOKEN_SECRET`
- `RESEND_API_KEY`
- `OPENAI_API_KEY`
- `GEMINI_API_KEY`
- `OLLAMA_BASE_URL`
- `DEFAULT_AI_PROVIDER`
- `STORAGE_BACKEND`
- `LOCAL_STORAGE_PATH`
- `S3_BUCKET`
- `S3_REGION`
- `S3_ENDPOINT_URL`
- `S3_ACCESS_KEY_ID`
- `S3_SECRET_ACCESS_KEY`
- `SENTRY_DSN`
- `STRIPE_SECRET_KEY`
- `PUBLIC_APP_DOMAIN`

Frontend variables:

- `VITE_API_BASE_URL`

## Operations

```powershell
.\scripts\migrate.ps1
.\scripts\backup-postgres.ps1
.\scripts\validate-stack.ps1
.\scripts\production-preflight.ps1 -BackendEnvFile KnowledgeForge-backend\.env.production
```

Production-oriented templates live in `docker-compose.prod.yml` and `ops/`. They include Caddy TLS/domain routing, Prometheus scrape configuration, alert rules, a Grafana dashboard seed, and backup/release guidance.
