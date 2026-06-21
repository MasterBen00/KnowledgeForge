# Local Development

This guide explains how to run KnowledgeForge on a local machine for product testing, backend work, frontend work, and full-stack validation.

## Recommended Path: Docker Compose

Docker Compose is the easiest way to run the full system because it starts PostgreSQL with PGVector, Redis, the FastAPI API, the RQ worker, and the Vue web app together.

```powershell
docker compose up --build -d postgres redis api worker web
docker compose exec -T api alembic upgrade head
```

Open:

- Web app: `http://localhost:5173`
- API root: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- Readiness: `http://localhost:8000/api/v1/ready`
- Metrics: `http://localhost:8000/api/v1/metrics`

If local PostgreSQL or Redis already use the default ports:

```powershell
$env:POSTGRES_PORT=15432
$env:REDIS_PORT=16379
docker compose up --build -d postgres redis api worker web
docker compose exec -T api alembic upgrade head
```

## Local Login Flow

The app uses passwordless magic-link login. In local mode, the API returns a development login URL instead of sending real email.

1. Open `http://localhost:5173/login`.
2. Enter any email address.
3. Click the local dev login link shown by the page.
4. The app verifies the token, sets the session cookie, and loads the dashboard.

The first user for an email domain becomes owner of a new organization. Later users with the same domain join as members by default.

## Upload And Search Smoke Test

1. Sign in locally.
2. Open `Workspaces` and create a workspace.
3. Open `Upload` and upload a `.txt`, `.md`, `.pdf`, `.docx`, `.csv`, `.json`, `.html`, code file, or `.zip`.
4. Wait for the worker to process the document.
5. Open `Search` and query terms from the upload.
6. Open `Chat` and ask a question about the uploaded material.

Supported ingestion formats include PDF, DOCX, TXT, Markdown, CSV, JSON, HTML, Python, TypeScript, JavaScript, ZIP archives, and repository-style exports inside ZIP files.

## Full Validation

Run:

```powershell
.\scripts\validate-stack.ps1
```

This script:

- Starts the Docker stack.
- Applies Alembic migrations.
- Checks `/api/v1/health` and `/api/v1/ready`.
- Runs backend pytest in the API container.
- Runs frontend production build.
- Runs frontend unit tests.
- Runs Playwright e2e tests.
- Prints final Docker service status.

## Backend-Only Development

Requirements:

- Python 3.14+
- PostgreSQL 18 with PGVector
- Redis

Install and run:

```powershell
cd KnowledgeForge-backend
pip install -e ".[dev]"
alembic upgrade head
uvicorn app.main:app --reload
```

Run the worker in a second terminal:

```powershell
cd KnowledgeForge-backend
python worker.py
```

Backend checks:

```powershell
pytest
ruff check .
```

## Frontend-Only Development

Requirements:

- Node 24+
- pnpm through Corepack or local installation

Install and run:

```powershell
cd KnowledgeForge-web
pnpm install
pnpm dev
```

By default the frontend expects the API at `http://localhost:8000/api/v1`. For another API URL, create a local environment file:

```text
VITE_API_BASE_URL=http://localhost:8000/api/v1
```

Frontend checks:

```powershell
pnpm build
pnpm test:unit -- --run
pnpm test:e2e -- --project=chromium
```

## Useful Docker Commands

```powershell
docker compose ps
docker compose logs -f api
docker compose logs -f worker
docker compose exec -T api alembic upgrade head
docker compose exec -T api pytest
docker compose down
docker compose down -v
```

Use `docker compose down -v` only when you intentionally want to remove local database and storage volumes.

## Local Troubleshooting

- API unhealthy: check `docker compose logs api` and `http://localhost:8000/api/v1/ready`.
- Redis unhealthy: check that no other service is occupying the configured Redis port.
- PostgreSQL port conflict: set `POSTGRES_PORT=15432`.
- Redis port conflict: set `REDIS_PORT=16379`.
- Upload stays queued: check `docker compose logs worker`.
- Chat returns fallback answers: configure OpenAI, Gemini, or Ollama provider credentials.
- Email is not sent locally: expected in `APP_ENV=local`; use the dev login link shown by the UI.
