import difflib
from pathlib import Path
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_org_member
from app.core.database import get_session
from app.core.security import utc_now
from app.models import (
    AuditAction,
    Document,
    DocumentStatus,
    DocumentVersion,
    KnowledgeSource,
    UsageMetric,
    User,
)
from app.schemas import (
    DocumentCompareResponse,
    DocumentRead,
    DocumentRestoreResponse,
    DocumentVersionRead,
    KnowledgeSourceCreate,
    KnowledgeSourceRead,
    UploadAccepted,
)
from app.services.audit import audit_service
from app.services.billing import billing_service
from app.services.ingestion import ingestion_service
from app.services.storage import storage_service

router = APIRouter()


@router.post("/knowledge-sources", response_model=KnowledgeSourceRead, status_code=status.HTTP_201_CREATED)
async def create_knowledge_source(
    organization_id: UUID,
    payload: KnowledgeSourceCreate,
    user: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> KnowledgeSource:
    source = KnowledgeSource(
        organization_id=organization_id,
        workspace_id=payload.workspace_id,
        source_type=payload.source_type,
        name=payload.name,
        metadata_=payload.metadata,
    )
    db.add(source)
    await db.flush()
    await audit_service.record(
        db,
        action=AuditAction.admin_action,
        organization_id=organization_id,
        user_id=user.id,
        resource_type="knowledge_source",
        resource_id=source.id,
    )
    await db.commit()
    await db.refresh(source)
    return source


@router.post("/workspaces/{workspace_id}/documents", response_model=UploadAccepted, status_code=status.HTTP_202_ACCEPTED)
async def upload_document(
    organization_id: UUID,
    workspace_id: UUID,
    file: UploadFile = File(...),
    user: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> UploadAccepted:
    allowed_suffixes = {".pdf", ".docx", ".txt", ".md", ".csv", ".json", ".html", ".py", ".ts", ".js", ".zip"}
    suffix = Path(file.filename or "").suffix.lower()
    if suffix not in allowed_suffixes:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported file type")

    await billing_service.assert_within_quota(
        db, organization_id=organization_id, metric=UsageMetric.documents, increment=1
    )

    try:
        stored = await storage_service.save_upload(organization_id, workspace_id, file)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail=str(exc)) from exc

    document = Document(
        organization_id=organization_id,
        workspace_id=workspace_id,
        created_by_id=user.id,
        title=Path(file.filename or "Untitled").stem,
        file_name=file.filename or "upload.bin",
        file_type=suffix.lstrip("."),
        storage_key=stored.storage_key,
        checksum_sha256=stored.checksum_sha256,
        status=DocumentStatus.queued,
    )
    db.add(document)
    await db.flush()
    version = DocumentVersion(
        document_id=document.id,
        uploaded_by_id=user.id,
        version_number=1,
        storage_key=stored.storage_key,
        checksum_sha256=stored.checksum_sha256,
        metadata_={"size_bytes": stored.size_bytes},
    )
    db.add(version)
    await billing_service.assert_within_quota(
        db, organization_id=organization_id, metric=UsageMetric.storage_bytes, increment=stored.size_bytes
    )
    await billing_service.record_usage(
        db,
        organization_id=organization_id,
        workspace_id=workspace_id,
        metric=UsageMetric.storage_bytes,
        quantity=stored.size_bytes,
        source_type="document",
        source_id=document.id,
    )
    await audit_service.record(
        db,
        action=AuditAction.upload,
        organization_id=organization_id,
        user_id=user.id,
        resource_type="document",
        resource_id=document.id,
    )
    await db.commit()
    await ingestion_service.enqueue_document(document.id)
    return UploadAccepted(document_id=document.id, version_id=version.id, status=document.status, queued_at=utc_now())


@router.get("/workspaces/{workspace_id}/documents", response_model=list[DocumentRead])
async def list_documents(
    organization_id: UUID,
    workspace_id: UUID,
    _: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> list[Document]:
    rows = await db.scalars(
        select(Document).where(
            Document.organization_id == organization_id,
            Document.workspace_id == workspace_id,
            Document.deleted_at.is_(None),
        )
    )
    return list(rows.all())


@router.get("/documents/{document_id}", response_model=DocumentRead)
async def get_document(
    organization_id: UUID,
    document_id: UUID,
    _: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> Document:
    document = await db.get(Document, document_id)
    if not document or document.organization_id != organization_id or document.deleted_at:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Document not found")
    return document


@router.get("/documents/{document_id}/versions", response_model=list[DocumentVersionRead])
async def list_versions(
    organization_id: UUID,
    document_id: UUID,
    _: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> list[DocumentVersion]:
    rows = await db.scalars(
        select(DocumentVersion)
        .join(Document, Document.id == DocumentVersion.document_id)
        .where(Document.organization_id == organization_id, Document.id == document_id)
        .order_by(DocumentVersion.version_number.desc())
    )
    return list(rows.all())


@router.get("/documents/{document_id}/compare", response_model=DocumentCompareResponse)
async def compare_versions(
    organization_id: UUID,
    document_id: UUID,
    left_version_id: UUID,
    right_version_id: UUID,
    _: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> DocumentCompareResponse:
    versions = await db.scalars(
        select(DocumentVersion)
        .join(Document, Document.id == DocumentVersion.document_id)
        .where(
            Document.organization_id == organization_id,
            Document.id == document_id,
            DocumentVersion.id.in_([left_version_id, right_version_id]),
        )
    )
    by_id = {version.id: version for version in versions.all()}
    if len(by_id) != 2:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Version not found")
    left_text = (by_id[left_version_id].extracted_text or "").splitlines()
    right_text = (by_id[right_version_id].extracted_text or "").splitlines()
    diff = list(difflib.unified_diff(left_text, right_text, n=3))
    changed = [{"line": index + 1, "text": line} for index, line in enumerate(diff[:200])]
    return DocumentCompareResponse(
        left_version_id=left_version_id,
        right_version_id=right_version_id,
        summary=f"{len(diff)} changed diff lines detected.",
        changed_chunks=changed,
    )


@router.post("/documents/{document_id}/versions/{version_id}/restore", response_model=DocumentRestoreResponse)
async def restore_version(
    organization_id: UUID,
    document_id: UUID,
    version_id: UUID,
    user: User = Depends(require_org_member),
    db: AsyncSession = Depends(get_session),
) -> DocumentRestoreResponse:
    document = await db.get(Document, document_id)
    version = await db.get(DocumentVersion, version_id)
    if (
        not document
        or not version
        or document.organization_id != organization_id
        or version.document_id != document.id
    ):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Version not found")

    latest_number = int(
        await db.scalar(
            select(func.max(DocumentVersion.version_number)).where(DocumentVersion.document_id == document.id)
        )
        or 0
    )
    restored = DocumentVersion(
        document_id=document.id,
        uploaded_by_id=user.id,
        version_number=latest_number + 1,
        storage_key=version.storage_key,
        checksum_sha256=version.checksum_sha256,
        extracted_text=version.extracted_text,
        metadata_={**(version.metadata_ or {}), "restored_from": str(version.id)},
        is_restored=True,
    )
    document.storage_key = version.storage_key
    document.checksum_sha256 = version.checksum_sha256
    document.status = DocumentStatus.queued
    db.add(restored)
    await audit_service.record(
        db,
        action=AuditAction.admin_action,
        organization_id=organization_id,
        user_id=user.id,
        resource_type="document_version",
        resource_id=version.id,
        metadata={"restored": True},
    )
    await db.commit()
    await db.refresh(restored)
    await ingestion_service.enqueue_document(document.id)
    return DocumentRestoreResponse(
        document_id=document.id,
        restored_version_id=version.id,
        active_version_id=restored.id,
        status=document.status,
    )
