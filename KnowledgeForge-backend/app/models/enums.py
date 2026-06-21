from enum import StrEnum


class Role(StrEnum):
    owner = "owner"
    admin = "admin"
    member = "member"


class DocumentStatus(StrEnum):
    queued = "queued"
    processing = "processing"
    completed = "completed"
    failed = "failed"


class KnowledgeSourceType(StrEnum):
    document = "document"
    folder = "folder"
    repository = "repository"
    note = "note"
    collection = "collection"


class ChatRole(StrEnum):
    user = "user"
    assistant = "assistant"
    system = "system"


class AuditAction(StrEnum):
    login = "login"
    logout = "logout"
    upload = "upload"
    delete = "delete"
    invite = "invite"
    permission_change = "permission_change"
    document_processing = "document_processing"
    chat_activity = "chat_activity"
    admin_action = "admin_action"


class BillingInterval(StrEnum):
    monthly = "monthly"
    annual = "annual"


class SubscriptionStatus(StrEnum):
    trialing = "trialing"
    active = "active"
    past_due = "past_due"
    canceled = "canceled"
    incomplete = "incomplete"


class UsageMetric(StrEnum):
    documents = "documents"
    storage_bytes = "storage_bytes"
    embeddings = "embeddings"
    chat_messages = "chat_messages"
    ai_tokens = "ai_tokens"


class ProviderName(StrEnum):
    openai = "openai"
    gemini = "gemini"
    ollama = "ollama"
