from typing import Any


class AppError(Exception):
    """Base for all domain errors. Handlers map these to HTTP responses."""

    def __init__(self, message: str, *, code: str = "app_error", details: Any = None) -> None:
        self.message = message
        self.code = code
        self.details = details
        super().__init__(message)


class NotFoundError(AppError):
    def __init__(self, message: str = "Resource not found", *, details: Any = None) -> None:
        super().__init__(message, code="not_found", details=details)


class ConflictError(AppError):
    def __init__(self, message: str = "Conflict", *, details: Any = None) -> None:
        super().__init__(message, code="conflict", details=details)


class ValidationAppError(AppError):
    def __init__(self, message: str = "Validation failed", *, details: Any = None) -> None:
        super().__init__(message, code="validation_error", details=details)


class UnauthorizedError(AppError):
    def __init__(self, message: str = "Unauthorized", *, details: Any = None) -> None:
        super().__init__(message, code="unauthorized", details=details)


class ForbiddenError(AppError):
    def __init__(self, message: str = "Forbidden", *, details: Any = None) -> None:
        super().__init__(message, code="forbidden", details=details)


class ProcessingError(AppError):
    """Raised when an async pipeline step fails (parse, extract, etc.)."""

    def __init__(self, message: str = "Processing failed", *, details: Any = None) -> None:
        super().__init__(message, code="processing_error", details=details)
