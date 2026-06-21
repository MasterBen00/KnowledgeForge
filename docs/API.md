# API

Base path: `/api/v1`

OpenAPI:

- Swagger UI: `/docs`
- OpenAPI JSON: `/api/v1/openapi.json`

## Authentication

- `POST /auth/magic-link`: request passwordless sign-in link.
- `POST /auth/verify`: exchange magic token for session cookie and CSRF cookie.
- `GET /auth/me`: return current user and memberships.
- `POST /auth/logout`: revoke current session and clear cookies.

## Organizations

- `GET /organizations`
- `POST /organizations`
- `GET /organizations/{organization_id}/members`
- `POST /organizations/{organization_id}/invites`

## Workspaces

- `GET /organizations/{organization_id}/workspaces`
- `POST /organizations/{organization_id}/workspaces`
- `GET /organizations/{organization_id}/workspaces/{workspace_id}`

## Documents

- `POST /organizations/{organization_id}/knowledge-sources`
- `POST /organizations/{organization_id}/workspaces/{workspace_id}/documents`
- `GET /organizations/{organization_id}/workspaces/{workspace_id}/documents`
- `GET /organizations/{organization_id}/documents/{document_id}`
- `GET /organizations/{organization_id}/documents/{document_id}/versions`
- `GET /organizations/{organization_id}/documents/{document_id}/compare`
- `POST /organizations/{organization_id}/documents/{document_id}/versions/{version_id}/restore`

## Chat

- `POST /organizations/{organization_id}/chat-sessions`
- `POST /organizations/{organization_id}/chat-sessions/{session_id}/messages`
- `POST /organizations/{organization_id}/chat-sessions/{session_id}/stream`
- `GET /organizations/{organization_id}/chat-sessions/{session_id}/messages`

## Search

- `GET /organizations/{organization_id}/search?q=...&mode=hybrid`

Filters include workspace, document, author, file type, created-after, and created-before. Modes are `keyword`, `semantic`, and `hybrid`.

## Billing

- `GET /plans`
- `GET /organizations/{organization_id}/billing`
- `POST /organizations/{organization_id}/billing/subscription`
- `POST /organizations/{organization_id}/billing/usage`

Billing responses include the active subscription, plan limits, invoices, and usage totals for documents, storage bytes, embedding chunks, chat messages, and AI tokens.

## Settings

- `GET /organizations/{organization_id}/settings/providers`
- `PUT /organizations/{organization_id}/settings/providers`
- `PATCH /organizations/{organization_id}/settings`

Provider settings store model/base URL/default preferences and secret references. Secret values remain environment-managed rather than being returned to the frontend.

## Admin and Observability

- `GET /admin/stats`
- `GET /health`
- `GET /ready`
- `GET /metrics`

Metrics are returned in Prometheus exposition format.
