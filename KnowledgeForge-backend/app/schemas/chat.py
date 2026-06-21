from uuid import UUID

from pydantic import Field

from app.models.enums import ChatRole
from app.schemas.common import APIModel, Timestamped


class ChatSessionCreate(APIModel):
    workspace_id: UUID
    title: str = "New chat"


class ChatSessionRead(Timestamped):
    organization_id: UUID
    workspace_id: UUID
    user_id: UUID
    title: str


class ChatMessageRead(APIModel):
    id: UUID
    role: ChatRole
    content: str
    citations: list[dict]
    confidence_score: int | None


class ChatRequest(APIModel):
    message: str = Field(min_length=1, max_length=12000)


class ChatResponse(APIModel):
    message: ChatMessageRead
    retrieved_context: list[dict]
