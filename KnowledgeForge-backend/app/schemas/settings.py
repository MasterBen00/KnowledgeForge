from uuid import UUID

from pydantic import Field

from app.models.enums import ProviderName
from app.schemas.common import APIModel, Timestamped


class ProviderConfigurationUpsert(APIModel):
    workspace_id: UUID | None = None
    provider: ProviderName
    display_name: str = Field(min_length=2, max_length=120)
    chat_model: str = Field(min_length=1, max_length=160)
    embedding_model: str = Field(min_length=1, max_length=160)
    base_url: str | None = Field(default=None, max_length=500)
    api_key_secret_ref: str | None = Field(default=None, max_length=240)
    is_default: bool = False
    settings: dict = Field(default_factory=dict)


class ProviderConfigurationRead(Timestamped):
    organization_id: UUID
    workspace_id: UUID | None
    provider: ProviderName
    display_name: str
    chat_model: str
    embedding_model: str
    base_url: str | None
    api_key_secret_ref: str | None
    is_default: bool
    settings: dict


class OrganizationSettingsUpdate(APIModel):
    settings: dict = Field(default_factory=dict)
