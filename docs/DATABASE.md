# Database

## Decisions

- UUID primary keys are used for all externally meaningful records.
- Soft deletion is available on tenant-owned records through `deleted_at`.
- Audit columns are represented by `created_at` and `updated_at`.
- PGVector stores chunk embeddings in PostgreSQL to simplify operational deployment.
- `pg_trgm` supports future keyword and hybrid search.

## Core Tables

- `organizations`
- `users`
- `memberships`
- `workspaces`
- `magic_link_tokens`
- `sessions`
- `knowledge_sources`
- `documents`
- `document_versions`
- `document_chunks`
- `embeddings`
- `chat_sessions`
- `chat_messages`
- `audit_events`
- `plans`
- `subscriptions`
- `usage_records`
- `invoices`
- `provider_configurations`

## Migration

Initial schema lives in `KnowledgeForge-backend/alembic/versions/0001_initial_schema.py`. It enables `vector` and `pg_trgm` extensions, then creates tables from the SQLAlchemy metadata.
