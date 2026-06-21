# Deployment Guide

This guide explains how to deploy KnowledgeForge on a VPS, AWS, Azure, or Vercel plus a backend host. The same core services are required in every deployment.

## Required Services

KnowledgeForge needs:

- Web frontend: static Vue build served by Nginx, Caddy, Vercel, or another static host.
- API: FastAPI container running `uvicorn app.main:app`.
- Worker: Python container running `python worker.py`.
- PostgreSQL with PGVector and `pg_trgm`.
- Redis for Redis Queue jobs.
- Object storage: local persistent volume or S3-compatible bucket.
- Email provider: Resend for magic links.
- AI provider: OpenAI, Gemini, or Ollama.
- Monitoring: Prometheus metrics, Sentry errors, dashboarding, and alert routing.
- Backups: database backups and object storage lifecycle policy.

## Production Environment

Start from:

- `KnowledgeForge-backend/.env.production.example`
- `KnowledgeForge-web/.env.production.example`

Required backend values include:

```text
APP_ENV=production
DATABASE_URL=postgresql+asyncpg://...
REDIS_URL=redis://...
WEB_BASE_URL=https://knowledgeforge.example.com
CORS_ORIGINS=["https://knowledgeforge.example.com"]
TOKEN_SECRET=<64+ byte random secret>
RESEND_API_KEY=<real key>
EMAIL_FROM=KnowledgeForge <login@your-domain.example>
DEFAULT_AI_PROVIDER=openai
OPENAI_API_KEY=<real key>
STORAGE_BACKEND=s3
S3_BUCKET=<bucket>
S3_REGION=<region>
S3_ACCESS_KEY_ID=<key>
S3_SECRET_ACCESS_KEY=<secret>
SENTRY_DSN=<dsn>
STRIPE_SECRET_KEY=<key>
PUBLIC_APP_DOMAIN=knowledgeforge.example.com
```

Validate before deployment:

```powershell
.\scripts\production-preflight.ps1 -BackendEnvFile KnowledgeForge-backend\.env.production
```

## VPS Or Single VM

This is the simplest production path for small teams.

Recommended layout:

- Ubuntu or Debian VM.
- Docker and Docker Compose.
- Caddy for TLS and reverse proxy.
- `docker-compose.yml` plus `docker-compose.prod.yml`.
- Persistent Docker volumes for PostgreSQL, Redis, API storage if local, Caddy, and Grafana.
- S3-compatible object storage for safer production file storage.

Deployment steps:

```powershell
docker compose -f docker-compose.yml -f docker-compose.prod.yml up --build -d
docker compose exec -T api alembic upgrade head
```

Then verify:

```powershell
Invoke-RestMethod https://api.your-domain.example/api/v1/ready
Invoke-WebRequest https://your-domain.example -UseBasicParsing
```

VPS notes:

- Replace domains in `ops/Caddyfile`.
- Store production env values outside source control.
- Use a firewall to expose only ports `80` and `443`.
- Schedule `scripts/backup-postgres.ps1` or an equivalent database backup command.
- Keep Docker images and OS packages patched.

## AWS

Typical AWS shape:

- API and worker containers in ECS, EKS, or another container runtime.
- Web container in ECS or static frontend on S3 plus CDN.
- PostgreSQL service that supports PGVector, or a self-managed PGVector container.
- Redis through a managed cache service or a Redis container.
- S3 bucket for document storage.
- Load balancer or Caddy/Nginx reverse proxy.
- Secrets in a managed secret store.
- Cloud logs and metrics routed to your monitoring stack.

High-level steps:

1. Build and push API, worker, and web images to a container registry.
2. Provision PostgreSQL and enable PGVector and `pg_trgm`.
3. Provision Redis.
4. Create an S3 bucket and restrict IAM access to the application.
5. Configure backend production environment variables.
6. Run `scripts/production-preflight.ps1` locally against the same env values, or run the equivalent Python check in CI.
7. Run Alembic migrations.
8. Deploy API and worker.
9. Deploy web.
10. Verify readiness, metrics, login, upload, ingestion, search, and chat.

AWS storage notes:

- Use a private bucket.
- Deny public object access.
- Give the API and worker only the bucket permissions they need.
- Configure lifecycle retention based on your compliance requirements.

## Azure

Typical Azure shape:

- API and worker containers in Azure Container Apps, AKS, App Service for Containers, or a VM.
- Web container in the same platform, Static Web Apps, or another static host.
- PostgreSQL service that supports vector search, or a self-managed PGVector container.
- Redis through Azure Cache for Redis or a Redis container.
- Object storage through an S3-compatible service, an S3 gateway, or a small storage-provider adapter for Azure Blob Storage.
- Secrets in a managed secret store.
- Logs and metrics routed to your monitoring stack.

High-level steps:

1. Build API, worker, and web images.
2. Push images to a registry.
3. Provision PostgreSQL and Redis.
4. Configure object storage.
5. Configure backend production environment variables.
6. Run production preflight.
7. Run Alembic migrations.
8. Deploy API and worker with the same image but different commands.
9. Deploy web with `VITE_API_BASE_URL` pointing at the API.
10. Verify readiness, metrics, login, upload, ingestion, search, and chat.

Azure storage note:

The current backend ships local and S3-compatible storage. For native Azure Blob Storage without an S3-compatible layer, add a storage adapter in `KnowledgeForge-backend/app/services/storage.py`.

## Vercel

Vercel is a good frontend host for the Vue app, but it should not host the full KnowledgeForge backend because the platform still needs a long-running API, worker, PostgreSQL, Redis, and storage.

Recommended Vercel shape:

- Deploy `KnowledgeForge-web` to Vercel.
- Deploy API and worker on AWS, Azure, a VPS, or another container platform.
- Use managed PostgreSQL, Redis, and object storage.
- Set `VITE_API_BASE_URL=https://api.your-domain.example/api/v1` in Vercel.
- Set backend `CORS_ORIGINS=["https://your-vercel-app.vercel.app","https://your-custom-domain.example"]`.

Frontend build command:

```text
pnpm build
```

Frontend output directory:

```text
dist
```

Vercel deployment notes:

- Configure a custom domain for the frontend before production launch.
- Keep the API on a stable HTTPS domain.
- Confirm cookies work with your frontend and API domains.
- Set `WEB_BASE_URL` to the frontend URL.
- Set `PUBLIC_APP_DOMAIN` to the user-facing app domain.

## Migrations

Run migrations before or during each API release:

```powershell
docker compose exec -T api alembic upgrade head
```

For managed deployments, run the same command inside a one-off backend task or CI release job.

## Observability

Endpoints:

- Liveness: `/api/v1/health`
- Readiness: `/api/v1/ready`
- Prometheus metrics: `/api/v1/metrics`

Included templates:

- `ops/prometheus.yml`
- `ops/alert-rules.yml`
- `ops/grafana-dashboard.json`
- `ops/Caddyfile`

Track at minimum:

- API request rate, status, and latency.
- Worker queue depth.
- Database availability.
- Redis availability.
- Document processing failures.
- Upload volume and storage growth.
- Provider/API errors.
- Login and admin audit events.

## Backups

Back up:

- PostgreSQL database.
- Uploaded files or S3 bucket.
- Production environment and secret references.
- Caddy state if using automatic TLS.
- Grafana dashboards if modified in production.

See `ops/backup-schedule.md`.

## Release Checklist

1. Confirm CI is green.
2. Run production preflight.
3. Review migrations.
4. Build and publish images.
5. Apply migrations.
6. Deploy API and worker.
7. Deploy web.
8. Verify `/api/v1/ready`.
9. Verify login.
10. Upload a document and confirm worker ingestion.
11. Run search.
12. Run chat.
13. Check metrics and Sentry.
14. Confirm backups are scheduled.
15. Complete the security review in `docs/SECURITY_REVIEW.md`.
