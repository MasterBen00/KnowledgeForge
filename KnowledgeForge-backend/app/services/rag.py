from dataclasses import asdict, dataclass
from uuid import UUID

from sqlalchemy import desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Document, DocumentChunk, Embedding
from app.services.providers import get_ai_provider


@dataclass(frozen=True)
class RetrievedContext:
    chunk_id: UUID
    document_id: UUID
    title: str
    snippet: str
    score: float
    source_url: str | None = None

    def to_dict(self) -> dict:
        data = asdict(self)
        data["chunk_id"] = str(self.chunk_id)
        data["document_id"] = str(self.document_id)
        return data


class RAGService:
    async def retrieve(
        self,
        db: AsyncSession,
        *,
        organization_id: UUID,
        workspace_id: UUID | None,
        query: str,
        document_id: UUID | None = None,
        file_type: str | None = None,
        mode: str = "hybrid",
        limit: int = 6,
    ) -> list[RetrievedContext]:
        if mode == "keyword":
            return await self.keyword_search(
                db,
                organization_id=organization_id,
                workspace_id=workspace_id,
                query=query,
                document_id=document_id,
                file_type=file_type,
                limit=limit,
            )
        if mode == "semantic":
            return await self.semantic_search(
                db,
                organization_id=organization_id,
                workspace_id=workspace_id,
                query=query,
                document_id=document_id,
                file_type=file_type,
                limit=limit,
            )

        semantic = await self.semantic_search(
            db,
            organization_id=organization_id,
            workspace_id=workspace_id,
            query=query,
            document_id=document_id,
            file_type=file_type,
            limit=limit,
        )
        keyword = await self.keyword_search(
            db,
            organization_id=organization_id,
            workspace_id=workspace_id,
            query=query,
            document_id=document_id,
            file_type=file_type,
            limit=limit,
        )
        merged: dict[UUID, RetrievedContext] = {item.chunk_id: item for item in semantic}
        for item in keyword:
            if item.chunk_id in merged:
                current = merged[item.chunk_id]
                merged[item.chunk_id] = RetrievedContext(
                    chunk_id=current.chunk_id,
                    document_id=current.document_id,
                    title=current.title,
                    snippet=current.snippet,
                    score=current.score + item.score,
                    source_url=current.source_url,
                )
            else:
                merged[item.chunk_id] = item
        return sorted(merged.values(), key=lambda item: item.score, reverse=True)[:limit]

    async def semantic_search(
        self,
        db: AsyncSession,
        *,
        organization_id: UUID,
        workspace_id: UUID | None,
        query: str,
        document_id: UUID | None,
        file_type: str | None,
        limit: int,
    ) -> list[RetrievedContext]:
        provider = get_ai_provider()
        query_vector = await provider.embed(query)
        distance = Embedding.vector.cosine_distance(query_vector).label("distance")
        statement = (
            select(DocumentChunk, Document, distance)
            .join(Document, Document.id == DocumentChunk.document_id)
            .join(Embedding, Embedding.chunk_id == DocumentChunk.id)
            .where(DocumentChunk.organization_id == organization_id)
        )
        statement = self._apply_filters(statement, workspace_id, document_id, file_type)
        rows = await db.execute(statement.order_by(distance).limit(limit))
        return [
            RetrievedContext(
                chunk_id=chunk.id,
                document_id=document.id,
                title=document.title,
                snippet=self._snippet(chunk.content, query),
                score=max(0.0, 1.0 - float(distance_value or 0.0)),
            )
            for chunk, document, distance_value in rows.all()
        ]

    async def keyword_search(
        self,
        db: AsyncSession,
        *,
        organization_id: UUID,
        workspace_id: UUID | None,
        query: str,
        document_id: UUID | None,
        file_type: str | None,
        limit: int,
    ) -> list[RetrievedContext]:
        similarity = func.similarity(DocumentChunk.content, query).label("similarity")
        statement = (
            select(DocumentChunk, Document, similarity)
            .join(Document, Document.id == DocumentChunk.document_id)
            .where(
                DocumentChunk.organization_id == organization_id,
                or_(DocumentChunk.content.ilike(f"%{query}%"), Document.title.ilike(f"%{query}%")),
            )
        )
        statement = self._apply_filters(statement, workspace_id, document_id, file_type)
        rows = await db.execute(statement.order_by(desc(similarity), DocumentChunk.created_at.desc()).limit(limit))
        return [
            RetrievedContext(
                chunk_id=chunk.id,
                document_id=document.id,
                title=document.title,
                snippet=self._snippet(chunk.content, query),
                score=float(score or 0.25),
            )
            for chunk, document, score in rows.all()
        ]

    async def generate_answer(self, *, query: str, context: list[RetrievedContext]) -> tuple[str, int, list[dict]]:
        if not context:
            return (
                "I do not have enough indexed knowledge to answer that yet. Upload and process documents first.",
                15,
                [],
            )

        prompt = self.build_prompt(query, context)
        answer = await get_ai_provider().complete(prompt=prompt)
        citations = [
            {"document_id": str(item.document_id), "chunk_id": str(item.chunk_id), "title": item.title}
            for item in context[:5]
        ]
        confidence = min(95, max(35, round(sum(item.score for item in context[:5]) / max(1, len(context[:5])) * 100)))
        return answer, confidence, citations

    async def stream_answer(self, *, query: str, context: list[RetrievedContext]):
        prompt = self.build_prompt(query, context)
        async for token in get_ai_provider().stream_complete(prompt=prompt):
            yield token

    def build_prompt(self, query: str, context: list[RetrievedContext]) -> str:
        context_block = "\n\n".join(
            f"[{index + 1}] {item.title} ({item.chunk_id})\n{item.snippet}"
            for index, item in enumerate(context)
        )
        return (
            "Answer using only the provided KnowledgeForge context. Include concise source references "
            "when useful. If the context is insufficient, say so.\n\n"
            f"Question:\n{query}\n\nContext:\n{context_block}"
        )

    def _apply_filters(self, statement, workspace_id: UUID | None, document_id: UUID | None, file_type: str | None):
        if workspace_id:
            statement = statement.where(DocumentChunk.workspace_id == workspace_id)
        if document_id:
            statement = statement.where(Document.id == document_id)
        if file_type:
            statement = statement.where(Document.file_type == file_type)
        return statement

    def _snippet(self, content: str, query: str, window: int = 480) -> str:
        lower = content.lower()
        index = lower.find(query.lower())
        if index < 0:
            return content[:window]
        start = max(0, index - window // 3)
        return content[start : start + window]


rag_service = RAGService()
