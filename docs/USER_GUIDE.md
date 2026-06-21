# User Guide

KnowledgeForge is organized around organizations and workspaces. An organization owns users, billing, provider settings, and audit history. Workspaces group documents for teams, projects, departments, repositories, or operational domains.

## Dashboard

The dashboard shows:

- Total documents.
- Indexed chunks.
- Active jobs.
- Members.
- Recent processing pipeline status.
- Recent activity.

![KnowledgeForge dashboard](assets/screenshots/dashboard.png)

## Workspaces

Use workspaces to separate knowledge areas. Common examples:

- Engineering platform docs.
- Sales and customer enablement.
- Operations policies.
- Product research.
- Source code and repository exports.

Owners and admins can create workspaces from the Workspaces page.

## Uploading Knowledge

Open Upload, select a workspace, and choose a file. The API validates the file type and size, stores the upload, creates a document record, then queues background ingestion.

The worker extracts text, detects language, chunks content, generates embeddings, stores vectors, and marks the document completed or failed.

Supported formats:

- PDF
- DOCX
- TXT
- Markdown
- CSV
- JSON
- HTML
- Python, TypeScript, JavaScript, and similar code files
- ZIP archives
- Repository-style exports inside ZIP files

## Documents

The document library shows uploaded files and processing status:

- `queued`: accepted and waiting for a worker.
- `processing`: worker is extracting and indexing.
- `completed`: searchable and usable in chat.
- `failed`: processing failed and the failure reason is stored.

Document details include metadata, versions, and compare/restore-ready version records.

## Search

Search supports:

- `keyword`: lexical search over chunk text.
- `semantic`: vector similarity search.
- `hybrid`: combined keyword and semantic retrieval.

Filters include workspace, document, author, file type, and date range. Results return snippets, scores, document IDs, chunk IDs, and source URLs when available.

## Chat

Chat retrieves relevant chunks from the selected workspace, assembles context, calls the configured AI provider, and stores the conversation. Responses include:

- Assistant message.
- Retrieved context.
- Citations.
- Confidence score.

Streaming chat is available through the server-sent events endpoint and the frontend token streaming flow.

## Admin

The admin dashboard shows live organization and system metrics:

- User counts.
- Organization and workspace counts.
- Document counts.
- Embedding counts.
- Storage usage.
- Processing status.
- Audit activity.

## Settings

Settings includes:

- AI provider configuration.
- Chat and embedding model settings.
- Provider base URL for Ollama or compatible APIs.
- Secret reference names.
- Default provider selection.
- Billing overview, plan selection, and usage quotas.

Provider secrets are not returned to the frontend. Store actual secret values in deployment environment variables or a secret manager.

## Billing And Quotas

Plans define limits for:

- Documents.
- Storage bytes.
- Embedding chunks.
- Chat messages.
- AI tokens.

Uploads and chat messages check quota before accepting new work. Enterprise plans can use unlimited limits.

## Local Demo Behavior

When the API is unavailable or no session exists, the frontend keeps seed data visible so the UI remains inspectable. In a running local Docker stack, use the login flow to exercise real API-backed behavior.
