from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import (
    AuditAction,
    Document,
    DocumentChunk,
    DocumentStatus,
    DocumentVersion,
    Embedding,
)
from app.services.audit import audit_service
from app.services.extraction import text_extraction_service
from app.services.providers import get_ai_provider
from app.services.queue import get_queue
from app.services.storage import storage_service


class IngestionService:
    async def enqueue_document(self, document_id: UUID) -> str:
        queue = get_queue()
        job = queue.enqueue(
            "app.workers.tasks.process_document_job",
            str(document_id),
            job_timeout="30m",
            result_ttl=86400,
            failure_ttl=604800,
        )
        return job.id

    async def process_document(self, db: AsyncSession, document_id: UUID) -> None:
        document = await db.get(Document, document_id)
        if not document:
            return

        document.status = DocumentStatus.processing
        document.failure_reason = None
        await db.commit()

        try:
            version = await db.scalar(
                select(DocumentVersion)
                .where(DocumentVersion.document_id == document.id)
                .order_by(DocumentVersion.version_number.desc())
            )
            if not version:
                raise ValueError("Missing document version")

            path = storage_service.resolve(version.storage_key)
            extraction = text_extraction_service.extract(path, document.file_name)
            version.extracted_text = extraction.text
            version.metadata_ = {**(version.metadata_ or {}), **extraction.metadata}
            document.language = extraction.language

            existing_chunks = await db.scalars(
                select(DocumentChunk).where(DocumentChunk.document_id == document.id)
            )
            for chunk in existing_chunks.all():
                await db.execute(delete(Embedding).where(Embedding.chunk_id == chunk.id))
            await db.execute(delete(DocumentChunk).where(DocumentChunk.document_id == document.id))
            await db.flush()

            provider = get_ai_provider()
            for index, content in enumerate(self.chunk_text(extraction.text)):
                chunk = DocumentChunk(
                    organization_id=document.organization_id,
                    workspace_id=document.workspace_id,
                    document_id=document.id,
                    version_id=version.id,
                    chunk_index=index,
                    content=content,
                    token_count=max(1, len(content.split())),
                    metadata_={"language": extraction.language, "source_file": document.file_name},
                )
                db.add(chunk)
                await db.flush()
                vector = await provider.embed(content[:8000])
                db.add(
                    Embedding(
                        organization_id=document.organization_id,
                        workspace_id=document.workspace_id,
                        chunk_id=chunk.id,
                        provider=provider.__class__.__name__.removesuffix("Provider").lower(),
                        model="configured",
                        vector=vector,
                    )
                )

            document.status = DocumentStatus.completed
            await audit_service.record(
                db,
                action=AuditAction.document_processing,
                organization_id=document.organization_id,
                user_id=document.created_by_id,
                resource_type="document",
                resource_id=document.id,
                metadata={"status": "completed"},
            )
            await db.commit()
        except Exception as exc:
            document.status = DocumentStatus.failed
            document.failure_reason = str(exc)[:2000]
            await audit_service.record(
                db,
                action=AuditAction.document_processing,
                organization_id=document.organization_id,
                user_id=document.created_by_id,
                resource_type="document",
                resource_id=document.id,
                metadata={"status": "failed", "reason": document.failure_reason},
            )
            await db.commit()
            raise

    def chunk_text(self, text: str, *, chunk_size: int = 1200, overlap: int = 160) -> list[str]:
        text = text.strip()
        if not text:
            return ["No extractable text was found in this document."]
        try:
            from llama_index.core.node_parser import SentenceSplitter

            splitter = SentenceSplitter(chunk_size=chunk_size, chunk_overlap=overlap)
            chunks = splitter.split_text(text)
            if chunks:
                return chunks
        except Exception:
            pass
        if len(text) <= chunk_size:
            return [text]
        chunks: list[str] = []
        start = 0
        while start < len(text):
            chunks.append(text[start : start + chunk_size])
            start += chunk_size - overlap
        return chunks


ingestion_service = IngestionService()
