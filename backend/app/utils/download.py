import httpx

from app.core.exceptions import ProcessingError


def download_bytes(url: str, *, timeout_seconds: float = 60.0) -> bytes:
    """Download a remote file into memory. Used by Celery workers before parsing."""
    try:
        with httpx.Client(timeout=timeout_seconds, follow_redirects=True) as client:
            response = client.get(url)
            response.raise_for_status()
            content = response.content
    except Exception as exc:
        raise ProcessingError(
            "Failed to download file from storage",
            details={"url": url, "reason": str(exc)},
        ) from exc

    if not content:
        raise ProcessingError("Downloaded file is empty", details={"url": url})

    return content
