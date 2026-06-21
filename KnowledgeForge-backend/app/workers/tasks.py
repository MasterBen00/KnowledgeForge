import asyncio
from uuid import UUID

from app.core.database import SessionLocal
from app.services.ingestion import ingestion_service


def process_document_job(document_id: str) -> None:
    asyncio.run(_process(UUID(document_id)))


async def _process(document_id: UUID) -> None:
    async with SessionLocal() as db:
        await ingestion_service.process_document(db, document_id)
