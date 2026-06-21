from app.schemas.common import APIModel


class SystemStats(APIModel):
    organizations: int
    users: int
    workspaces: int
    documents: int
    embeddings: int
    storage_bytes: int
    recent_activity: list[dict]
