from fastapi import APIRouter

from app.api.v1 import (
    admin,
    auth,
    billing,
    chat,
    documents,
    health,
    organizations,
    search,
    settings,
    workspaces,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(organizations.router, prefix="/organizations", tags=["organizations"])
api_router.include_router(workspaces.router, prefix="/organizations/{organization_id}/workspaces", tags=["workspaces"])
api_router.include_router(documents.router, prefix="/organizations/{organization_id}", tags=["documents"])
api_router.include_router(chat.router, prefix="/organizations/{organization_id}", tags=["chat"])
api_router.include_router(search.router, prefix="/organizations/{organization_id}", tags=["search"])
api_router.include_router(admin.router, prefix="/admin", tags=["admin"])
api_router.include_router(billing.router, tags=["billing"])
api_router.include_router(settings.router, tags=["settings"])
