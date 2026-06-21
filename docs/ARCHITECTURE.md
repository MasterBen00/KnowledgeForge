# Architecture

## System Shape

KnowledgeForge is split into two applications:

- `KnowledgeForge-backend`: FastAPI, Pydantic v2, SQLAlchemy 2, Alembic, PostgreSQL 18, PGVector, Redis Queue.
- `KnowledgeForge-web`: Vue 3, TypeScript, Vite, Pinia, Vue Router, TailwindCSS v4, shadcn-style local Vue components.

## Backend Layers

- `app/core`: configuration, logging, database, request middleware, token helpers.
- `app/models`: SQLAlchemy domain models and enums.
- `app/schemas`: Pydantic request and response contracts.
- `app/services`: auth, email, audit, storage, extraction, ingestion, queue, providers, RAG, billing, and settings.
- `app/api/v1`: versioned REST routes.
- `app/workers`: Redis Queue task entrypoints.

## Tenancy

Tenancy is organization-first. Workspaces, documents, chunks, embeddings, chat sessions, chat messages, and audit events carry organization identifiers. Route dependencies enforce organization membership and admin roles.

## Authentication

Only passwordless email login is supported. Magic-link tokens are random, HMAC-SHA256 hashed at rest, expire after 15 minutes, and are single-use. Sessions are separate random tokens stored as HTTP-only cookies and hashed at rest. CSRF uses a double-submit cookie/header for unsafe cookie-authenticated requests.

## RAG Pipeline

Uploads are persisted first, then enqueued through Redis Queue. Workers extract text, detect language, chunk content with LlamaIndex sentence splitting, generate embeddings, and store vectors in PGVector. Retrieval supports semantic, keyword, and hybrid modes. Chat generation assembles context with citations and supports streaming responses.

Extraction adapters cover PDF, DOCX, TXT, Markdown, CSV, JSON, HTML, code files, ZIP archives, and repository-style exports inside ZIP files.

## AI Providers

Provider adapters support OpenAI-compatible APIs, Gemini, and Ollama. When credentials or local providers are unavailable, deterministic local embeddings and fallback answers keep development flows usable.

## Storage

Local storage is the default provider. S3-compatible storage is also implemented through the same storage service, with local cache reads for ingestion workers.

## Billing and Quotas

Plans, subscriptions, invoices, usage records, and provider settings are stored in PostgreSQL. Upload and chat routes enforce plan limits for document count, storage, and chat usage before accepting new work.

## Security

The API uses HTTP-only sessions, CSRF protection, per-path rate limiting, security headers, role dependencies, production secret validation, file type checks, and audit logging.

## Operations

Docker Compose is the default production-like runtime. Additional templates cover production Compose overlays, Caddy TLS routing, Prometheus metrics, Grafana dashboards, alert rules, backup scheduling, and release/migration runbooks.
