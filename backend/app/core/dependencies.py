from typing import Annotated
from uuid import UUID

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import UnauthorizedError
from app.core.security import extract_subject
from app.db.session import get_db
from app.models.candidate import Candidate
from app.services.candidate.candidate_service import CandidateService

DbSession = Annotated[AsyncSession, Depends(get_db)]

_bearer = HTTPBearer(auto_error=False)


async def get_current_candidate(
    db: DbSession,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(_bearer)],
) -> Candidate:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedError("Missing or invalid authorization header")

    try:
        candidate_id: UUID = extract_subject(credentials.credentials)
    except (JWTError, ValueError):
        raise UnauthorizedError("Invalid or expired token") from None

    service = CandidateService(db)
    return await service.get_by_id(candidate_id)


CurrentCandidate = Annotated[Candidate, Depends(get_current_candidate)]
