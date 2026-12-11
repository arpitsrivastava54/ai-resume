from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class ProviderUploadResult:
    public_url: str
    provider_key: str
    file_size_bytes: int
    provider_metadata: dict[str, Any]


class StorageProviderBase(ABC):
    @property
    @abstractmethod
    def provider_name(self) -> str:
        pass

    @abstractmethod
    def upload(
        self,
        *,
        file_bytes: bytes,
        filename: str,
        content_type: str,
        object_key: str,
    ) -> ProviderUploadResult:
        pass

    @abstractmethod
    def delete(self, provider_key: str) -> None:
        pass
