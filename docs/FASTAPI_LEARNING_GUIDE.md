# FastAPI Learning Guide For KnowledgeForge

This guide teaches FastAPI through the actual KnowledgeForge backend. It explains what each part of this project is doing, why FastAPI works that way, and which important FastAPI features are not used here but are worth learning.

Use this guide with the backend open in your editor:

```text
KnowledgeForge-backend/
  app/
    main.py
    api/
    core/
    models/
    schemas/
    services/
    workers/
  alembic/
  tests/
  pyproject.toml
```

## Learning Goals

After working through this guide, you should understand:

- What FastAPI is and how it fits into a Python web backend.
- How requests travel from the browser to a path operation function.
- How routing, dependencies, schemas, services, middleware, and database sessions work.
- How KnowledgeForge uses FastAPI for auth, uploads, search, chat, admin stats, billing, readiness, and metrics.
- How to add a new production-style endpoint.
- How to test FastAPI routes.
- What FastAPI features are not used here yet, and when to reach for them.

## 1. What FastAPI Is

FastAPI is a Python web framework for building HTTP APIs. It is built around:

- Python type hints.
- Pydantic models for validation and serialization.
- Starlette for the ASGI web layer.
- OpenAPI generation for interactive API documentation.
- Dependency injection for reusable request-time logic.

When you write this:

```python
from fastapi import FastAPI

app = FastAPI()


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
```

FastAPI does several things:

- Registers `GET /health`.
- Converts the returned dictionary to JSON.
- Generates OpenAPI docs.
- Validates inputs when your function declares parameters or schemas.
- Runs the handler inside an ASGI server such as Uvicorn.

KnowledgeForge uses FastAPI as the API layer. The AI, billing, ingestion, storage, and search logic lives in services. FastAPI receives requests, validates them, runs dependencies, calls services, and returns responses.

## 2. The Request Lifecycle In This Project

A typical KnowledgeForge request flows like this:

```text
Browser or API client
  -> Uvicorn ASGI server
  -> FastAPI app in app/main.py
  -> middleware stack
  -> API router in app/api/router.py
  -> route module in app/api/v1/*.py
  -> dependencies in app/api/deps.py
  -> SQLAlchemy session from app/core/database.py
  -> service in app/services/*.py
  -> database/models/storage/providers
  -> Pydantic response schema
  -> JSON response
```

Example: uploading a document.

```text
POST /api/v1/organizations/{organization_id}/workspaces/{workspace_id}/documents
  -> CsrfMiddleware checks CSRF token
  -> RateLimitMiddleware checks request rate
  -> require_org_member confirms the user belongs to the organization
  -> get_session creates an AsyncSession
  -> upload_document validates file type and quota
  -> storage_service saves the file
  -> SQLAlchemy creates Document and DocumentVersion rows
  -> ingestion_service enqueues a Redis Queue job
  -> FastAPI returns UploadAccepted as JSON
```

The key idea: FastAPI should coordinate request/response behavior. It should not become a giant file full of business logic.

## 3. Project Structure And Responsibilities

KnowledgeForge separates concerns like this:

```text
app/main.py
  Creates the FastAPI app, configures middleware, includes routers.

app/api/router.py
  Connects route modules into one versioned API router.

app/api/deps.py
  Reusable FastAPI dependencies for auth and authorization.

app/api/v1/*.py
  Path operation functions: auth, documents, chat, search, billing, etc.

app/core/*.py
  Infrastructure: config, database, middleware, security, metrics, logging.

app/schemas/*.py
  Pydantic request and response models.

app/models/*.py
  SQLAlchemy database models and enums.

app/services/*.py
  Business logic and integrations.

app/workers/*.py
  Background job entrypoints.
```

This is a strong production layout because each layer has a narrow job.

Bad pattern:

```python
@router.post("/documents")
async def upload_document(...):
    # validate auth
    # parse file
    # call AI provider
    # insert chunks
    # compute billing
    # send email
    # 400 lines later...
```

Better pattern:

```python
@router.post("/documents", response_model=UploadAccepted)
async def upload_document(...):
    await billing_service.assert_within_quota(...)
    stored = await storage_service.save_upload(...)
    document = Document(...)
    await ingestion_service.enqueue_document(document.id)
    return UploadAccepted(...)
```

The route stays readable. The hard work lives in services.

## 4. The FastAPI App: app/main.py

KnowledgeForge creates the app in `app/main.py`.

Important pieces:

```python
app = FastAPI(
    title="KnowledgeForge API",
    version="0.1.0",
    description="AI-powered team knowledge base and RAG platform.",
    openapi_url=f"{settings.api_prefix}/openapi.json",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)
```

Concepts:

- `title`, `version`, and `description` appear in OpenAPI docs.
- `openapi_url` controls where the OpenAPI JSON is served.
- `docs_url` serves Swagger UI.
- `redoc_url` serves ReDoc.
- `lifespan` runs startup and shutdown logic.

KnowledgeForge uses:

```text
Swagger UI: /docs
OpenAPI JSON: /api/v1/openapi.json
ReDoc: /redoc
```

## 5. Lifespan: Startup And Shutdown

In modern FastAPI, lifespan is the recommended way to run startup/shutdown code.

KnowledgeForge:

```python
@asynccontextmanager
async def lifespan(_: FastAPI):
    configure_logging()
    if settings.sentry_dsn:
        sentry_sdk.init(...)
    await init_database()
    yield
    await close_database()
```

What happens:

1. App starts.
2. Logging is configured.
3. Sentry is initialized if configured.
4. Production config is validated by `init_database()`.
5. App serves requests.
6. On shutdown, database connections are disposed.

Mental model:

```text
before yield = startup
after yield = shutdown
```

Use lifespan for:

- Connecting pools.
- Validating config.
- Loading models.
- Starting telemetry.
- Closing network resources.

Do not use lifespan for:

- Long-running jobs that should be separate workers.
- Request-specific data.
- Work that should happen in migrations.

## 6. Routers And Path Operations

FastAPI routes are called path operations. They combine:

- HTTP method: `GET`, `POST`, `PATCH`, `DELETE`.
- Path: `/organizations/{organization_id}/workspaces`.
- Function: the Python code that handles the request.
- Input declarations.
- Response model.

Example from `app/api/v1/workspaces.py`:

```python
@router.post("", response_model=WorkspaceRead, status_code=status.HTTP_201_CREATED)
async def create_workspace(
    organization_id: UUID,
    payload: WorkspaceCreate,
    _: User = Depends(require_org_admin),
    db: AsyncSession = Depends(get_session),
) -> Workspace:
    ...
```

FastAPI understands:

- `organization_id: UUID` comes from the path because the router prefix contains `{organization_id}`.
- `payload: WorkspaceCreate` comes from the request JSON body.
- `Depends(require_org_admin)` is a dependency.
- `Depends(get_session)` creates a database session.
- `response_model=WorkspaceRead` controls output serialization.
- `status_code=201` changes the success response status.

## 7. API Router Composition

KnowledgeForge uses one top-level API router in `app/api/router.py`:

```python
api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(organizations.router, prefix="/organizations", tags=["organizations"])
...
```

Then `app/main.py` attaches that router:

```python
app.include_router(api_router, prefix=settings.api_prefix)
```

With `settings.api_prefix = "/api/v1"`, every route is versioned:

```text
/api/v1/auth/magic-link
/api/v1/organizations
/api/v1/organizations/{organization_id}/workspaces
/api/v1/organizations/{organization_id}/search
```

Why version APIs?

- You can later add `/api/v2`.
- Clients know which contract they are using.
- Breaking changes can be isolated.

## 8. Path Parameters, Query Parameters, And Bodies

FastAPI decides where a parameter comes from based on the function signature.

### Path Parameters

```python
async def get_workspace(organization_id: UUID, workspace_id: UUID):
    ...
```

If the route path includes `{organization_id}` and `{workspace_id}`, FastAPI parses those path segments into UUID objects. Invalid UUIDs produce a validation error before your route runs.

### Query Parameters

From `app/api/v1/search.py`:

```python
async def search(
    organization_id: UUID,
    q: str = Query(min_length=1, max_length=500),
    mode: str = Query(default="hybrid", pattern="^(keyword|semantic|hybrid)$"),
    workspace_id: UUID | None = None,
    document_id: UUID | None = None,
):
    ...
```

These become:

```text
GET /api/v1/organizations/{org_id}/search?q=rag&mode=hybrid&workspace_id=...
```

`Query(...)` adds validation and OpenAPI documentation.

### Request Body

If a parameter is a Pydantic model, FastAPI treats it as JSON body:

```python
payload: WorkspaceCreate
```

Request:

```json
{
  "name": "Platform",
  "slug": "platform",
  "description": "Engineering documents"
}
```

FastAPI validates it before the route runs.

### Files And Forms

From `app/api/v1/documents.py`:

```python
file: UploadFile = File(...)
```

That means the client must send `multipart/form-data`.

`UploadFile` is better than raw bytes for larger files because it gives you a file-like object, metadata, and streaming behavior.

## 9. Pydantic Schemas

FastAPI uses Pydantic models for:

- Request body validation.
- Response serialization.
- OpenAPI schema generation.
- Editor/type support.

KnowledgeForge schemas live in:

```text
app/schemas/
```

Example pattern:

```python
class WorkspaceCreate(APIModel):
    name: str
    slug: str
    description: str | None = None


class WorkspaceRead(APIModel):
    id: UUID
    organization_id: UUID
    name: str
    slug: str
    description: str | None
    created_at: datetime
```

Why separate create and read schemas?

- Create schema describes what the client is allowed to send.
- Read schema describes what the API returns.
- You avoid accidentally exposing internal fields.
- You can require fields in one direction and optional fields in another.

## 10. Response Models

Route example:

```python
@router.get("/documents/{document_id}", response_model=DocumentRead)
async def get_document(...) -> Document:
    return document
```

Even though the function returns a SQLAlchemy `Document`, FastAPI serializes it through `DocumentRead`.

Benefits:

- Output is filtered to the public API contract.
- Types are documented in OpenAPI.
- Clients get consistent JSON.
- Internal fields such as secrets or hashes stay hidden.

Important habit:

Never rely on "whatever the ORM object has" as your public API. Always use response models for production APIs.

## 11. Dependency Injection

Dependency injection is one of FastAPI's most important ideas.

In KnowledgeForge:

```python
db: AsyncSession = Depends(get_session)
user: User = Depends(require_org_member)
_: User = Depends(require_org_admin)
```

FastAPI sees `Depends(...)`, calls the dependency, and passes the result into your route.

Dependencies can:

- Read cookies.
- Read headers.
- Open database sessions.
- Authenticate users.
- Enforce permissions.
- Parse reusable filters.
- Provide service objects.
- Raise HTTP errors before the route runs.

### Database Session Dependency

In `app/core/database.py`:

```python
async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with SessionLocal() as session:
        yield session
```

This is a yield dependency.

Mental model:

```text
before yield: create resource
yield: provide it to route
after route finishes: cleanup
```

For each request that needs a DB session, FastAPI creates an `AsyncSession` and closes it after the request.

### Auth Dependency

In `app/api/deps.py`, `current_user` reads the session cookie:

```python
async def current_user(
    db: AsyncSession = Depends(get_session),
    session_token: str | None = Cookie(default=None, alias=settings.session_cookie_name),
) -> User:
    user = await auth_service.get_user_for_session(db, session_token)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    return user
```

If no valid user exists, it raises `HTTPException`. The route never runs.

### Authorization Dependencies

```python
async def require_org_member(organization_id: UUID, user: User = Depends(current_user)) -> User:
    if not membership_for(user, organization_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Organization access denied")
    return user
```

This dependency depends on another dependency. FastAPI resolves the tree.

Dependency chain:

```text
route
  -> require_org_member
      -> current_user
          -> get_session
          -> Cookie(...)
```

This is why FastAPI dependencies are powerful: auth and authorization become composable.

## 12. HTTPException

FastAPI uses `HTTPException` to stop normal execution and return an error response.

Example:

```python
raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")
```

Response:

```json
{
  "detail": "Workspace not found"
}
```

Common statuses:

- `400 Bad Request`: invalid business input.
- `401 Unauthorized`: not logged in or invalid auth.
- `403 Forbidden`: logged in but not allowed.
- `404 Not Found`: resource does not exist or should not be visible.
- `409 Conflict`: duplicate or conflicting resource.
- `413 Payload Too Large`: upload too large.
- `422 Unprocessable Entity`: FastAPI/Pydantic validation error.
- `429 Too Many Requests`: rate limit.
- `500 Internal Server Error`: unhandled server error.

KnowledgeForge uses `HTTPException` for auth failures, missing resources, quota failures, duplicate slugs, unsupported file types, and upload size failures.

## 13. Middleware

Middleware wraps every request. It runs before and after route handling.

KnowledgeForge middleware lives in `app/core/middleware.py`.

Configured in `app/main.py`:

```python
app.add_middleware(RequestIdMiddleware)
app.add_middleware(MetricsMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(CsrfMiddleware)
app.add_middleware(CORSMiddleware, ...)
```

Middleware is useful for cross-cutting behavior:

- Request IDs.
- Logging.
- Metrics.
- CORS.
- Security headers.
- Rate limiting.
- CSRF checks.

Middleware should not usually load a full user, query complex business objects, or contain route-specific behavior. Use dependencies for route-specific behavior.

### Request ID Middleware

Adds or preserves an `x-request-id` header.

Why it matters:

- Logs can be tied to client reports.
- Reverse proxies and monitoring can trace a request.
- Debugging production issues becomes easier.

### Metrics Middleware

Records:

- Request count.
- Method.
- Path.
- Status.
- Latency.

Metrics are exposed at:

```text
/api/v1/metrics
```

### Security Headers Middleware

Adds headers like:

- `x-content-type-options: nosniff`
- `referrer-policy: strict-origin-when-cross-origin`
- `x-frame-options: DENY`

### Rate Limit Middleware

Tracks requests per client and path in a rolling 60-second window.

This is a simple in-process limiter. It is fine as a foundation. For horizontally scaled production, a Redis-backed limiter is stronger because every API instance shares the same counters.

### CSRF Middleware

KnowledgeForge uses cookie-based sessions. Unsafe methods like `POST` require a CSRF token header when a session cookie is present.

Flow:

```text
login sets kf_session cookie
login sets kf_csrf cookie
frontend sends x-csrf-token header
middleware compares header to cookie
```

This helps protect cookie-authenticated endpoints from cross-site request forgery.

## 14. CORS

CORS means Cross-Origin Resource Sharing. Browsers enforce it when a frontend domain calls an API domain.

KnowledgeForge config:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

Important:

- `allow_credentials=True` is needed for cookies.
- Production must not allow random origins.
- `CORS_ORIGINS` should only include trusted frontend URLs.

Local:

```text
CORS_ORIGINS=["http://localhost:5173"]
```

Production:

```text
CORS_ORIGINS=["https://knowledgeforge.example.com"]
```

## 15. Cookies And Sessions

KnowledgeForge uses passwordless login with session cookies.

On successful magic-link verification:

```python
response.set_cookie(
    settings.session_cookie_name,
    raw_session_token,
    max_age=settings.session_ttl_minutes * 60,
    httponly=True,
    secure=settings.app_env == "production",
    samesite="lax",
)
```

Important cookie flags:

- `httponly=True`: JavaScript cannot read the session token.
- `secure=True` in production: cookie only goes over HTTPS.
- `samesite="lax"`: reduces CSRF exposure while allowing normal navigation flows.

The database stores only a digest of the session token, not the raw token.

That is a strong pattern:

```text
browser has raw token
database has hash/digest
server hashes presented token and compares
```

If the database leaks, raw session tokens are not directly exposed.

## 16. Security In FastAPI

FastAPI has built-in security helpers for OAuth2, bearer tokens, API keys, and OpenAPI security schemes. KnowledgeForge does not use those built-in helpers heavily because it uses custom passwordless cookies and organization permissions.

KnowledgeForge security layers:

- Magic-link tokens are random and hashed.
- Sessions are random and hashed.
- Cookies are HTTP-only.
- CSRF double-submit token is required for unsafe requests.
- Rate limiting exists.
- Production secrets are validated on startup.
- CORS is restricted by config.
- File suffixes and upload size are validated.
- Organization membership dependencies enforce tenant access.
- Admin dependencies enforce privileged actions.
- Audit events are recorded.

FastAPI-specific lesson:

Use dependencies for identity and authorization. Use middleware for broad request mechanics.

## 17. Async And Await

Most KnowledgeForge route handlers are async:

```python
async def create_workspace(...):
    ...
```

This allows the server to handle other requests while awaiting I/O:

- Database calls.
- Redis calls.
- HTTP calls to providers.
- File reads/writes in async-compatible paths.

Important rule:

Async is not magic parallelism. It helps when your function spends time waiting on I/O. CPU-heavy work should go to a worker process or thread/process pool.

KnowledgeForge correctly sends document ingestion to a worker instead of doing it inside the upload request.

Bad:

```python
@router.post("/documents")
async def upload_document(...):
    # extract PDF, chunk, embed, write vectors, call AI
    # user waits for all of it
```

Better:

```python
@router.post("/documents")
async def upload_document(...):
    # save upload
    # create database rows
    # enqueue background job
    return UploadAccepted(...)
```

## 18. SQLAlchemy Async Sessions

FastAPI does not require SQLAlchemy, but it works well with it.

KnowledgeForge uses:

```python
engine = create_async_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, autoflush=False)
```

Route:

```python
db: AsyncSession = Depends(get_session)
```

Common async SQLAlchemy patterns:

```python
item = await db.get(Model, item_id)
row = await db.scalar(select(Model).where(Model.slug == slug))
rows = await db.scalars(select(Model).order_by(Model.created_at.desc()))
db.add(model)
await db.flush()
await db.commit()
await db.refresh(model)
```

Meaning:

- `db.add(model)`: stage insert/update.
- `flush()`: send SQL to database but do not commit transaction yet.
- `commit()`: make transaction permanent.
- `refresh(model)`: reload generated fields like IDs/timestamps.
- `scalar()`: get one scalar result.
- `scalars()`: get ORM objects from a select.

FastAPI's role is to inject the session. SQLAlchemy's role is database persistence.

## 19. Service Layer

KnowledgeForge route modules are intentionally thin. Business logic lives in services:

```text
auth_service
audit_service
billing_service
email_service
ingestion_service
rag_service
storage_service
```

Why a service layer helps:

- Keeps routes readable.
- Lets workers reuse logic.
- Makes tests easier.
- Prevents API concerns from leaking into business logic.
- Makes future CLI/admin jobs easier.

Example:

```python
await billing_service.assert_within_quota(...)
stored = await storage_service.save_upload(...)
await ingestion_service.enqueue_document(document.id)
```

When adding features, ask:

- Is this about HTTP validation? Put it in the route.
- Is this about auth/user lookup? Put it in a dependency.
- Is this business logic? Put it in a service.
- Is this database shape? Put it in models/migrations.
- Is this API contract? Put it in schemas.

## 20. File Uploads

KnowledgeForge upload route:

```python
@router.post("/workspaces/{workspace_id}/documents", response_model=UploadAccepted, status_code=202)
async def upload_document(
    organization_id: UUID,
    workspace_id: UUID,
    file: UploadFile = File(...),
    user: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> UploadAccepted:
    ...
```

Key points:

- `UploadFile = File(...)` tells FastAPI to expect multipart form data.
- `status_code=202` means accepted for asynchronous processing.
- The request returns before ingestion completes.

Good upload practices:

- Validate extension.
- Validate size.
- Store checksums.
- Store original filename separately from storage key.
- Never trust user-provided filenames as filesystem paths.
- Scan or validate content in production-sensitive environments.
- Process large files in background jobs.

KnowledgeForge does most of these and has a storage abstraction for local or S3-compatible storage.

## 21. Streaming Responses

KnowledgeForge uses Server-Sent Events for streaming chat:

```python
return StreamingResponse(events(), media_type="text/event-stream")
```

The generator yields events:

```python
yield "event: token\ndata: " + json.dumps({"token": token}) + "\n\n"
```

SSE is good for:

- Token streaming.
- Progress updates.
- One-way server-to-client messages.

WebSockets are better for:

- Two-way realtime collaboration.
- Multiplayer interactions.
- Chat rooms where both sides continuously send messages.
- Presence indicators.

KnowledgeForge uses SSE because chat response streaming is mostly server-to-client.

## 22. Background Work

FastAPI has a built-in `BackgroundTasks` feature, but KnowledgeForge does not use it for ingestion. It uses Redis Queue.

Why?

FastAPI `BackgroundTasks` run in the same web process after the response is sent. They are useful for small, quick tasks:

- Send a lightweight email.
- Write an analytics record.
- Trigger a cache update.

They are not ideal for:

- Long PDF parsing.
- Embedding generation.
- Multi-step ingestion.
- Retrying failed jobs.
- Work that must survive API restarts.

KnowledgeForge uses:

```text
Redis
RQ Queue
worker.py
app/workers/tasks.py
```

This is more production-friendly.

## 23. Health, Readiness, And Metrics

KnowledgeForge exposes:

```text
GET /api/v1/health
GET /api/v1/ready
GET /api/v1/metrics
```

Difference:

- Health: process is alive.
- Readiness: process can reach required dependencies.
- Metrics: Prometheus scrape data.

Readiness checks:

- Database connection.
- Redis ping.

Metrics include:

- HTTP request counts.
- HTTP request latency.
- Background queue depth.

This is important for deployment:

- Load balancers should use readiness.
- Kubernetes/ECS/Compose can mark unhealthy containers.
- Prometheus can alert on failures.

## 24. OpenAPI And Docs

FastAPI automatically generates OpenAPI from:

- Routes.
- Method decorators.
- Path parameters.
- Query parameters.
- Pydantic schemas.
- Response models.
- Status codes.
- Tags.

KnowledgeForge docs:

```text
Swagger UI: /docs
OpenAPI JSON: /api/v1/openapi.json
ReDoc: /redoc
```

Why this matters:

- Frontend developers can inspect endpoints.
- QA can test requests manually.
- You can generate API clients.
- The API contract is visible.

If an endpoint has vague types, the docs become vague. Strong schemas make strong docs.

## 25. Testing FastAPI

KnowledgeForge tests live in:

```text
KnowledgeForge-backend/tests/
```

The integration test uses:

```python
from httpx import ASGITransport, AsyncClient
from app.main import app
```

Pattern:

```python
async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
    response = await client.get("/api/v1/health")
```

This tests the FastAPI app without starting a real HTTP server.

Types of tests you should know:

- Unit tests for services.
- Route tests for request/response behavior.
- Auth tests for permissions.
- Integration tests with PostgreSQL/Redis.
- E2E tests through the frontend.

FastAPI also supports dependency overrides in tests:

```python
app.dependency_overrides[get_session] = fake_get_session
```

KnowledgeForge currently uses a mix of direct service tests and integration-gated API tests.

## 26. Configuration With Pydantic Settings

KnowledgeForge settings live in `app/core/config.py`.

```python
class Settings(BaseSettings):
    app_env: Literal["local", "test", "staging", "production"] = "local"
    database_url: str = ...
    redis_url: str = ...
    token_secret: str = ...
```

`BaseSettings` reads environment variables and `.env`.

Production validation:

```python
def validate_production(self) -> None:
    if self.app_env != "production":
        return
    ...
```

This makes the app fail fast if production secrets or domains are placeholders.

Good production rule:

Do not let a production app boot with local secrets, localhost CORS, fake API keys, or missing storage configuration.

## 27. How To Add A New Endpoint

Suppose you want to add a "pin document" feature.

### Step 1: Model

Add a database column or table in `app/models/domain.py`.

Example:

```python
is_pinned: Mapped[bool] = mapped_column(Boolean, default=False)
```

Then create an Alembic migration.

### Step 2: Schema

Add request/response schemas in `app/schemas/document.py`.

```python
class DocumentPinRequest(APIModel):
    is_pinned: bool
```

### Step 3: Service

Add business logic if needed.

```python
async def set_document_pin(db: AsyncSession, document: Document, is_pinned: bool) -> Document:
    document.is_pinned = is_pinned
    await db.flush()
    return document
```

### Step 4: Route

Add path operation in `app/api/v1/documents.py`.

```python
@router.patch("/documents/{document_id}/pin", response_model=DocumentRead)
async def pin_document(
    organization_id: UUID,
    document_id: UUID,
    payload: DocumentPinRequest,
    _: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> Document:
    document = await db.get(Document, document_id)
    if not document or document.organization_id != organization_id:
        raise HTTPException(status_code=404, detail="Document not found")
    document.is_pinned = payload.is_pinned
    await db.commit()
    await db.refresh(document)
    return document
```

### Step 5: Test

Test:

- Not logged in returns 401.
- Wrong org returns 403 or 404.
- Valid member can pin.
- Response model includes expected result.

### Step 6: Frontend

Add API client method and UI action.

## 28. Common FastAPI Mistakes

### Mistake: Putting Too Much Logic In Routes

Routes should orchestrate. Services should do business work.

### Mistake: Returning Raw Dicts Everywhere

Use response models for serious APIs.

### Mistake: Skipping Authorization Checks

Every tenant-owned route should enforce organization membership.

### Mistake: Doing Long Work In The Request

Use a worker for ingestion, embeddings, large exports, or slow provider calls.

### Mistake: Treating Async As Automatic Speed

Async helps I/O. It does not make CPU-heavy work disappear.

### Mistake: Allowing `*` CORS With Cookies

Cookie-authenticated apps need careful CORS origin control.

### Mistake: Leaking Secrets Through Schemas

Never return API keys, token hashes, password hashes, or secret values.

### Mistake: No Startup Validation

Production should fail fast when required config is missing.

## 29. Features Used In KnowledgeForge

KnowledgeForge uses:

- `FastAPI(...)` app creation.
- Lifespan startup/shutdown.
- `APIRouter`.
- Versioned routes.
- Path parameters.
- Query parameters and validation.
- Pydantic request schemas.
- Pydantic response models.
- `Depends`.
- Cookie parameter extraction.
- `HTTPException`.
- `UploadFile` and `File`.
- `StreamingResponse`.
- Custom middleware.
- CORS middleware.
- Async route functions.
- OpenAPI generation.
- Swagger UI and ReDoc.
- ASGI testing with HTTPX.

## 30. Features Not Used Here But Worth Learning

This section teaches FastAPI capabilities that are not central in KnowledgeForge today.

### 30.1 WebSockets

Use WebSockets for bidirectional realtime communication.

Example:

```python
from fastapi import FastAPI, WebSocket

app = FastAPI()


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    while True:
        message = await websocket.receive_text()
        await websocket.send_text(f"Echo: {message}")
```

When to use:

- Collaborative editing.
- Live cursors.
- Realtime dashboards.
- Multiplayer interactions.
- Presence and typing indicators.

KnowledgeForge uses SSE for chat streaming because the main need is server-to-client token output.

### 30.2 Built-In BackgroundTasks

Example:

```python
from fastapi import BackgroundTasks


def write_log(message: str) -> None:
    with open("events.log", "a") as file:
        file.write(message + "\n")


@app.post("/notify")
async def notify(background_tasks: BackgroundTasks):
    background_tasks.add_task(write_log, "notification sent")
    return {"status": "queued"}
```

Use for small follow-up tasks. Do not use for ingestion pipelines that need retries, durability, and workers.

### 30.3 OAuth2PasswordBearer

FastAPI has helpers for bearer-token auth:

```python
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


@app.get("/users/me")
async def read_users_me(token: str = Depends(oauth2_scheme)):
    return {"token": token}
```

KnowledgeForge does cookie-based passwordless auth instead.

Use bearer auth for:

- Public APIs.
- Mobile clients.
- Machine-to-machine integrations.
- Third-party developer APIs.

### 30.4 API Key Security Schemes

FastAPI can document API key auth in OpenAPI.

Useful for:

- Internal service APIs.
- Webhooks.
- Admin automation.
- CLI access.

KnowledgeForge could add this later for service accounts.

### 30.5 Dependency Overrides

FastAPI lets tests replace dependencies:

```python
app.dependency_overrides[get_session] = fake_get_session
```

Use this to:

- Swap real database for test database.
- Fake current user.
- Fake provider clients.
- Speed up route tests.

### 30.6 Custom Exception Handlers

You can register global exception handlers:

```python
from fastapi import Request
from fastapi.responses import JSONResponse


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError):
    return JSONResponse(status_code=400, content={"detail": str(exc)})
```

KnowledgeForge mostly raises `HTTPException` directly. Custom handlers are useful when services raise domain-specific exceptions.

### 30.7 Custom Response Classes

FastAPI can return:

- `JSONResponse`
- `HTMLResponse`
- `PlainTextResponse`
- `RedirectResponse`
- `FileResponse`
- `StreamingResponse`

KnowledgeForge uses `StreamingResponse` and normal JSON responses.

### 30.8 Mounted Sub-Applications

You can mount another ASGI app:

```python
app.mount("/static", StaticFiles(directory="static"), name="static")
```

Useful for:

- Static files.
- Admin sub-apps.
- Separate API surfaces.

KnowledgeForge serves the frontend separately through Vite/Nginx instead.

### 30.9 Router-Level Dependencies

You can apply dependencies to every route in a router:

```python
router = APIRouter(dependencies=[Depends(require_admin)])
```

KnowledgeForge mostly declares dependencies per route, which makes permissions explicit at the function level.

### 30.10 Response Model Include/Exclude

FastAPI supports advanced response filtering:

```python
@app.get("/items", response_model=Item, response_model_exclude_none=True)
```

This is useful when you want to omit nulls or hide fields in specific endpoints.

### 30.11 OpenAPI Customization

You can add tags, summaries, descriptions, examples, custom operation IDs, and OpenAPI extensions.

Useful for:

- Generated SDKs.
- Public developer APIs.
- Better Swagger UI documentation.

KnowledgeForge has basic tags and schemas. It could later add richer examples.

### 30.12 Sub-Dependencies With Classes

Dependencies do not have to be functions. They can be classes with `__call__`.

Useful for:

- Parameterized permission checks.
- Reusable filters.
- Feature flags.

Example:

```python
class RequireRole:
    def __init__(self, role: str):
        self.role = role

    async def __call__(self, user: User = Depends(current_user)) -> User:
        if user.role != self.role:
            raise HTTPException(status_code=403)
        return user
```

### 30.13 Form Data

FastAPI can parse form fields:

```python
from fastapi import Form


@app.post("/login")
async def login(username: str = Form(...), password: str = Form(...)):
    ...
```

KnowledgeForge uses JSON and multipart file uploads, not classic login forms.

### 30.14 Header Parameters

```python
from fastapi import Header


async def route(x_request_id: str | None = Header(default=None)):
    ...
```

KnowledgeForge reads some headers through middleware and request objects. Header dependencies are useful for API keys, idempotency keys, and client metadata.

### 30.15 Advanced Validation With Annotated

Modern FastAPI examples often use `typing.Annotated`:

```python
from typing import Annotated
from fastapi import Query


async def search(q: Annotated[str, Query(min_length=1, max_length=100)]):
    ...
```

KnowledgeForge uses the classic default-value style:

```python
q: str = Query(min_length=1, max_length=500)
```

Both work. `Annotated` is increasingly preferred because it keeps the default value separate from validation metadata.

## 31. FastAPI Mastery Roadmap

### Stage 1: Fundamentals

Learn:

- Path operations.
- Path/query/body parameters.
- Pydantic models.
- Response models.
- HTTP status codes.
- `HTTPException`.
- Swagger UI.

Practice:

- Add a simple CRUD endpoint.
- Add validation to query parameters.
- Return different status codes.

### Stage 2: Dependency Injection

Learn:

- `Depends`.
- Yield dependencies.
- Sub-dependencies.
- Dependencies for auth.
- Dependency overrides in tests.

Practice:

- Add a dependency that parses pagination.
- Add a dependency that checks organization membership.
- Override a dependency in a test.

### Stage 3: Production Structure

Learn:

- Router modules.
- Schema/model separation.
- Service layer.
- Database sessions.
- Migrations.
- Settings management.

Practice:

- Add a new feature across model, migration, schema, route, service, and tests.

### Stage 4: Security

Learn:

- Cookie auth.
- Bearer auth.
- OAuth2 helpers.
- CSRF.
- CORS.
- Rate limiting.
- Secure headers.
- Tenant isolation.

Practice:

- Add permission tests for every role.
- Add an API key auth dependency.

### Stage 5: Async And Workers

Learn:

- Async/await.
- Avoiding blocking calls.
- BackgroundTasks vs external workers.
- Streaming responses.
- WebSockets.

Practice:

- Add an SSE progress endpoint for ingestion.
- Add a WebSocket demo endpoint in a separate branch.

### Stage 6: Observability And Operations

Learn:

- Health vs readiness.
- Prometheus metrics.
- Request IDs.
- Structured logging.
- Sentry.
- Container healthchecks.
- Deployment preflight.

Practice:

- Add a metric for document processing failures.
- Add request ID to logs.

### Stage 7: API Design Mastery

Learn:

- REST resource design.
- Idempotency.
- Pagination.
- Filtering and sorting.
- Error contracts.
- OpenAPI customization.
- SDK generation.

Practice:

- Add cursor pagination to document listing.
- Add error response schemas.
- Generate a TypeScript client from OpenAPI.

## 32. Exercises In This Project

### Exercise 1: Add Pagination To Documents

Goal:

```text
GET /organizations/{org_id}/workspaces/{workspace_id}/documents?limit=20&offset=0
```

Learn:

- Query parameters.
- Response schemas.
- SQLAlchemy limit/offset.
- API compatibility.

### Exercise 2: Add A Document Processing Failure Metric

Goal:

```text
knowledgeforge_document_processing_failures_total
```

Learn:

- Prometheus counters.
- Worker instrumentation.
- Metrics endpoint.

### Exercise 3: Add API Key Auth For Service Accounts

Goal:

- Create service account model.
- Store hashed API keys.
- Add `x-api-key` dependency.
- Allow selected endpoints.

Learn:

- Header params.
- Security dependencies.
- OpenAPI security schemes.

### Exercise 4: Add WebSocket Notifications

Goal:

- WebSocket endpoint for processing status updates.
- Client subscribes to workspace events.

Learn:

- WebSockets.
- Connection management.
- Broadcast patterns.

### Exercise 5: Add Custom Exception Classes

Goal:

- Define `QuotaExceeded`.
- Raise from billing service.
- Convert to HTTP 402 in a global handler.

Learn:

- Exception handlers.
- Cleaner service boundaries.

## 33. Glossary

ASGI:
Python async server interface used by FastAPI/Starlette. Uvicorn runs the ASGI app.

Path operation:
A function connected to an HTTP method and path.

Router:
A group of related path operations.

Dependency:
A reusable callable FastAPI runs before a route to provide values or enforce behavior.

Pydantic model:
A typed validation and serialization model.

Response model:
A Pydantic model used to shape outbound API responses.

Middleware:
Code that wraps every request and response.

Lifespan:
Startup and shutdown lifecycle hook.

OpenAPI:
Machine-readable API schema generated by FastAPI.

Swagger UI:
Interactive browser UI for exploring OpenAPI endpoints.

Uvicorn:
ASGI server used to run FastAPI.

SQLAlchemy:
Database ORM/core toolkit used by KnowledgeForge.

Alembic:
Database migration tool used with SQLAlchemy.

RQ:
Redis Queue, used for background document processing.

SSE:
Server-Sent Events, used for one-way streaming from server to browser.

## 34. Official References

Use these as your primary references while learning:

- FastAPI first steps: https://fastapi.tiangolo.com/tutorial/first-steps/
- FastAPI dependencies: https://fastapi.tiangolo.com/tutorial/dependencies/
- FastAPI APIRouter reference: https://fastapi.tiangolo.com/reference/apirouter/
- FastAPI response models: https://fastapi.tiangolo.com/tutorial/response-model/
- FastAPI lifespan events: https://fastapi.tiangolo.com/advanced/events/
- FastAPI middleware: https://fastapi.tiangolo.com/tutorial/middleware/
- FastAPI security: https://fastapi.tiangolo.com/tutorial/security/
- FastAPI testing: https://fastapi.tiangolo.com/tutorial/testing/

## 35. How To Read The KnowledgeForge Backend

Read in this order:

1. `app/main.py`
2. `app/api/router.py`
3. `app/api/deps.py`
4. `app/api/v1/auth.py`
5. `app/core/database.py`
6. `app/schemas/auth.py`
7. `app/models/domain.py`
8. `app/services/auth.py`
9. `app/api/v1/documents.py`
10. `app/services/ingestion.py`
11. `app/api/v1/chat.py`
12. `app/services/rag.py`
13. `app/core/middleware.py`
14. `app/api/v1/health.py`
15. `tests/`

That path takes you from app boot, to routing, to auth, to persistence, to a real business workflow, to tests.

## 36. The Core Mental Model

FastAPI mastery is mostly learning where each responsibility belongs:

```text
FastAPI route:
  Receives HTTP, validates input, calls dependencies, calls services, returns schema.

Dependency:
  Provides request-scoped values or enforces reusable request rules.

Schema:
  Defines API input/output contracts.

Model:
  Defines database persistence.

Service:
  Owns business logic.

Middleware:
  Handles cross-cutting request/response mechanics.

Worker:
  Handles slow or durable background work.
```

When you can look at a feature and immediately know which layer owns which part, you are no longer just using FastAPI. You are designing with it.
