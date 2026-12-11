from io import BytesIO
from typing import Any

import cloudinary
import cloudinary.uploader

from app.core.config import get_settings
from app.enums import StorageProvider
from app.services.media.providers.base import ProviderUploadResult, StorageProviderBase


class CloudinaryStorageProvider(StorageProviderBase):
    @property
    def provider_name(self) -> str:
        return StorageProvider.CLOUDINARY.value

    def _configure(self) -> None:
        settings = get_settings()
        cloudinary.config(
            cloud_name=settings.cloudinary_cloud_name,
            api_key=settings.cloudinary_api_key,
            api_secret=settings.cloudinary_api_secret,
            secure=True,
        )

    def upload(
        self,
        *,
        file_bytes: bytes,
        filename: str,
        content_type: str,
        object_key: str,
    ) -> ProviderUploadResult:
        self._configure()
        settings = get_settings()
        result = cloudinary.uploader.upload(
            BytesIO(file_bytes),
            resource_type="raw",
            public_id=object_key,
            folder=settings.cloudinary_folder,
            overwrite=False,
        )
        metadata: dict[str, Any] = {
            "resource_type": result.get("resource_type", "raw"),
            "format": result.get("format"),
            "folder": settings.cloudinary_folder,
            "original_filename": filename,
            "content_type": content_type,
        }
        return ProviderUploadResult(
            public_url=result["secure_url"],
            provider_key=result["public_id"],
            file_size_bytes=int(result.get("bytes") or len(file_bytes)),
            provider_metadata=metadata,
        )

    def delete(self, provider_key: str) -> None:
        self._configure()
        cloudinary.uploader.destroy(provider_key, resource_type="raw", invalidate=True)
