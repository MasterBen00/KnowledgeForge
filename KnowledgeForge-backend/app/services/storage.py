import hashlib
from pathlib import Path
from uuid import UUID, uuid4

import boto3
from fastapi import UploadFile

from app.core.config import settings


class StoredFile:
    def __init__(self, storage_key: str, checksum_sha256: str, size_bytes: int) -> None:
        self.storage_key = storage_key
        self.checksum_sha256 = checksum_sha256
        self.size_bytes = size_bytes


class StorageService:
    async def save_upload(self, organization_id: UUID, workspace_id: UUID, file: UploadFile) -> StoredFile:
        suffix = Path(file.filename or "upload.bin").suffix
        storage_key = f"{organization_id}/{workspace_id}/{uuid4()}{suffix}"
        target = settings.local_storage_path / storage_key
        target.parent.mkdir(parents=True, exist_ok=True)

        digest = hashlib.sha256()
        size = 0
        with target.open("wb") as output:
            while chunk := await file.read(1024 * 1024):
                size += len(chunk)
                if size > settings.max_upload_bytes:
                    target.unlink(missing_ok=True)
                    raise ValueError("File exceeds upload limit")
                digest.update(chunk)
                output.write(chunk)
        if settings.storage_backend == "s3":
            self._s3_client().upload_file(str(target), settings.s3_bucket, storage_key)
        return StoredFile(storage_key=storage_key, checksum_sha256=digest.hexdigest(), size_bytes=size)

    def resolve(self, storage_key: str) -> Path:
        root = settings.local_storage_path.resolve()
        path = (root / storage_key).resolve()
        if root not in path.parents and path != root:
            raise ValueError("Storage path escapes configured root")
        if settings.storage_backend == "s3" and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            self._s3_client().download_file(settings.s3_bucket, storage_key, str(path))
        return path

    def usage_bytes(self) -> int:
        if settings.storage_backend == "s3":
            return self._s3_usage_bytes()
        root = settings.local_storage_path
        if not root.exists():
            return 0
        return sum(path.stat().st_size for path in root.rglob("*") if path.is_file())

    def _s3_client(self):
        if not settings.s3_bucket:
            raise ValueError("S3_BUCKET must be configured when STORAGE_BACKEND=s3")
        return boto3.client(
            "s3",
            region_name=settings.s3_region,
            endpoint_url=settings.s3_endpoint_url,
            aws_access_key_id=settings.s3_access_key_id,
            aws_secret_access_key=settings.s3_secret_access_key,
        )

    def _s3_usage_bytes(self) -> int:
        if not settings.s3_bucket:
            return 0
        total = 0
        paginator = self._s3_client().get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=settings.s3_bucket):
            total += sum(item.get("Size", 0) for item in page.get("Contents", []))
        return total


storage_service = StorageService()
