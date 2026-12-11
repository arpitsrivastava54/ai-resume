from app.core.config import get_settings
from app.core.exceptions import ValidationAppError
from app.enums import StorageProvider
from app.services.media.providers.base import StorageProviderBase
from app.services.media.providers.cloudinary import CloudinaryStorageProvider


def get_storage_provider() -> StorageProviderBase:
    provider = get_settings().media_storage_provider.lower()
    if provider == StorageProvider.CLOUDINARY.value:
        return CloudinaryStorageProvider()
    if provider == StorageProvider.S3.value:
        raise ValidationAppError(
            "S3 storage provider is not implemented yet",
            details={"provider": provider},
        )
    raise ValidationAppError(
        "Unsupported media storage provider",
        details={"provider": provider},
    )
