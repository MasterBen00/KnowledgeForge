# Roadmap

## Phase 1: Architecture, Database, Authentication

Implemented: domain schema, magic-link auth, session management, tenant roles, REST API boundaries, UI shell, Docker, and documentation.

## Phase 2: Organizations, Workspaces, Documents

Implemented: workspace APIs, upload UI integration, parser adapters, Redis Queue processing, document details, version comparison, and version restore.

## Phase 3: RAG Pipeline

Implemented: extraction, LlamaIndex chunking, embeddings, semantic/keyword/hybrid retrieval, context assembly, citation attribution, and provider adapters.

## Phase 4: Chat

Implemented: persisted chat messages, streaming responses, citations, confidence scoring, and multi-document retrieval.

## Phase 5: Search

Implemented: semantic, keyword, and hybrid ranking with workspace, document, author, file type, date filters, pagination, and sorting.

## Phase 6: Admin Dashboard

Implemented: storage usage, user statistics, document statistics, embedding statistics, and activity overview.

## Phase 7: Production Hardening

Implemented: rate limiting, CSRF protection, security headers, production secret validation, S3 storage provider, billing quotas, provider/model administration, CI, backups, migrations, worker deployment, Docker stack validation, and ops templates. A final launch security review remains a required operating step for each deployment.
