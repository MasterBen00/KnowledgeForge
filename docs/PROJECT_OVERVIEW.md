# KnowledgeForge Project Overview

KnowledgeForge is a production-oriented SaaS foundation for an AI-powered team knowledge base and RAG platform. Organizations can manage workspaces, upload knowledge sources, track document versions, search indexed knowledge, and chat with an AI assistant that returns citations and confidence.

![KnowledgeForge dashboard](assets/screenshots/dashboard.png)

## Product Scope

- Organization-based multi-tenancy with Owner, Admin, and Member roles.
- Passwordless magic-link authentication through Resend, with local development fallback logging.
- Document ingestion lifecycle: queued, processing, completed, failed.
- Document versioning, comparison, and restore-ready data model.
- RAG abstractions for OpenAI-compatible APIs, Gemini, and Ollama.
- Billing foundation with plans, subscriptions, invoices, usage records, and quota enforcement.
- Provider/model administration for organization-level AI settings.
- REST API with versioned routes and OpenAPI.
- Vue 3 SaaS interface covering landing, login, dashboard, workspace, upload, library, details, search, chat, admin, profile, and settings.

## Current Phase

Phase 1 through Phase 7 are implemented as a runnable production foundation: authentication, workspace/document flows, background ingestion, extraction, RAG, provider adapters, streaming chat, search, admin metrics, billing quotas, provider settings, security hardening, Docker validation, and deployment operations assets.
