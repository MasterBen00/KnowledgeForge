import json
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_org_member
from app.core.database import get_session
from app.models import AuditAction, ChatMessage, ChatRole, ChatSession, UsageMetric, User
from app.schemas import ChatRequest, ChatResponse, ChatSessionCreate, ChatSessionRead
from app.schemas.chat import ChatMessageRead
from app.services.audit import audit_service
from app.services.billing import billing_service
from app.services.rag import rag_service

router = APIRouter()


@router.post("/chat-sessions", response_model=ChatSessionRead, status_code=status.HTTP_201_CREATED)
async def create_chat_session(
    organization_id: UUID,
    payload: ChatSessionCreate,
    user: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> ChatSession:
    session = ChatSession(
        organization_id=organization_id,
        workspace_id=payload.workspace_id,
        user_id=user.id,
        title=payload.title,
    )
    db.add(session)
    await db.commit()
    await db.refresh(session)
    return session


@router.post("/chat-sessions/{session_id}/messages", response_model=ChatResponse)
async def post_message(
    organization_id: UUID,
    session_id: UUID,
    payload: ChatRequest,
    user: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> ChatResponse:
    session = await db.get(ChatSession, session_id)
    if not session or session.organization_id != organization_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found")
    await billing_service.assert_within_quota(
        db, organization_id=organization_id, metric=UsageMetric.chat_messages, increment=1
    )

    user_message = ChatMessage(
        organization_id=organization_id,
        workspace_id=session.workspace_id,
        session_id=session.id,
        role=ChatRole.user,
        content=payload.message,
        citations=[],
    )
    db.add(user_message)
    context = await rag_service.retrieve(
        db,
        organization_id=organization_id,
        workspace_id=session.workspace_id,
        query=payload.message,
    )
    answer, confidence, citations = await rag_service.generate_answer(query=payload.message, context=context)
    assistant_message = ChatMessage(
        organization_id=organization_id,
        workspace_id=session.workspace_id,
        session_id=session.id,
        role=ChatRole.assistant,
        content=answer,
        citations=citations,
        confidence_score=confidence,
    )
    db.add(assistant_message)
    await billing_service.record_usage(
        db,
        organization_id=organization_id,
        workspace_id=session.workspace_id,
        metric=UsageMetric.chat_messages,
        quantity=1,
        source_type="chat_session",
        source_id=session.id,
    )
    await audit_service.record(
        db,
        action=AuditAction.chat_activity,
        organization_id=organization_id,
        user_id=user.id,
        resource_type="chat_session",
        resource_id=session.id,
    )
    await db.commit()
    await db.refresh(assistant_message)
    return ChatResponse(
        message=ChatMessageRead.model_validate(assistant_message),
        retrieved_context=[item.to_dict() for item in context],
    )


@router.post("/chat-sessions/{session_id}/stream")
async def stream_message(
    organization_id: UUID,
    session_id: UUID,
    payload: ChatRequest,
    user: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> StreamingResponse:
    session = await db.get(ChatSession, session_id)
    if not session or session.organization_id != organization_id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Chat session not found")
    await billing_service.assert_within_quota(
        db, organization_id=organization_id, metric=UsageMetric.chat_messages, increment=1
    )

    user_message = ChatMessage(
        organization_id=organization_id,
        workspace_id=session.workspace_id,
        session_id=session.id,
        role=ChatRole.user,
        content=payload.message,
        citations=[],
    )
    db.add(user_message)
    await billing_service.record_usage(
        db,
        organization_id=organization_id,
        workspace_id=session.workspace_id,
        metric=UsageMetric.chat_messages,
        quantity=1,
        source_type="chat_session",
        source_id=session.id,
    )
    context = await rag_service.retrieve(
        db,
        organization_id=organization_id,
        workspace_id=session.workspace_id,
        query=payload.message,
    )
    await db.commit()

    async def events():
        collected: list[str] = []
        yield "event: context\ndata: " + json.dumps([item.to_dict() for item in context]) + "\n\n"
        async for token in rag_service.stream_answer(query=payload.message, context=context):
            collected.append(token)
            yield "event: token\ndata: " + json.dumps({"token": token}) + "\n\n"
        answer = "".join(collected)
        _, confidence, citations = await rag_service.generate_answer(query=payload.message, context=context)
        async with get_session_context() as write_db:
            write_db.add(
                ChatMessage(
                    organization_id=organization_id,
                    workspace_id=session.workspace_id,
                    session_id=session.id,
                    role=ChatRole.assistant,
                    content=answer,
                    citations=citations,
                    confidence_score=confidence,
                )
            )
            await audit_service.record(
                write_db,
                action=AuditAction.chat_activity,
                organization_id=organization_id,
                user_id=user.id,
                resource_type="chat_session",
                resource_id=session.id,
            )
            await write_db.commit()
        yield "event: done\ndata: {}\n\n"

    return StreamingResponse(events(), media_type="text/event-stream")


@router.get("/chat-sessions/{session_id}/messages", response_model=list[ChatMessageRead])
async def list_messages(
    organization_id: UUID,
    session_id: UUID,
    _: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> list[ChatMessage]:
    rows = await db.scalars(
        select(ChatMessage)
        .where(ChatMessage.organization_id == organization_id, ChatMessage.session_id == session_id)
        .order_by(ChatMessage.created_at)
    )
    return list(rows.all())


class get_session_context:
    def __init__(self):
        from app.core.database import SessionLocal

        self._factory = SessionLocal
        self._session = None

    async def __aenter__(self):
        self._session = self._factory()
        return self._session

    async def __aexit__(self, exc_type, exc, tb):
        await self._session.close()
