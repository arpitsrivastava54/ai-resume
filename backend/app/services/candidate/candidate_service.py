from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import ConflictError, NotFoundError, UnauthorizedError
from app.core.security import create_access_token, hash_password, verify_password
from app.models.candidate import Candidate
from app.repositories.candidate_repo import CandidateRepository
from app.schemas.candidate import (
    AuthResponse,
    CandidatePreferencesUpdate,
    CandidateRegisterRequest,
    CandidateResponse,
    TokenResponse,
)


class CandidateService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = CandidateRepository(session)

    async def register(self, payload: CandidateRegisterRequest) -> AuthResponse:
        existing = await self.repo.get_by_email(payload.email)
        if existing is not None:
            raise ConflictError("Email is already registered")

        candidate = Candidate(
            email=payload.email.lower(),
            hashed_password=hash_password(payload.password),
            full_name=payload.full_name.strip(),
        )
        candidate = await self.repo.create(candidate)
        return self._to_auth_response(candidate)

    async def login(self, email: str, password: str) -> AuthResponse:
        candidate = await self.repo.get_by_email(email)
        if candidate is None or not verify_password(password, candidate.hashed_password):
            raise UnauthorizedError("Invalid email or password")

        if not candidate.is_active:
            raise UnauthorizedError("Account is inactive")

        return self._to_auth_response(candidate)

    async def get_by_id(self, candidate_id: UUID) -> Candidate:
        candidate = await self.repo.get_active_by_id(candidate_id)
        if candidate is None:
            raise NotFoundError("Candidate not found")
        return candidate

    async def update_me(
        self,
        candidate_id: UUID,
        payload: CandidatePreferencesUpdate,
    ) -> CandidateResponse:
        candidate = await self.get_by_id(candidate_id)
        updates = payload.model_dump(exclude_unset=True, mode="json")
        if "full_name" in updates and updates["full_name"] is not None:
            updates["full_name"] = updates["full_name"].strip()

        candidate = await self.repo.update(candidate, updates)
        # Preferences feed provided_by_user — refresh merged profile, then score
        from app.services.candidate.profile_service import CandidateProfileService

        await CandidateProfileService(self.repo.session).rebuild(candidate_id)
        await self.repo.session.commit()
        from app.workers.tasks.resume_tasks import score_candidate_resume_task

        score_candidate_resume_task.delay(str(candidate_id))
        return CandidateResponse.model_validate(candidate)

    def _to_auth_response(self, candidate: Candidate) -> AuthResponse:
        token = create_access_token(subject=candidate.id)
        return AuthResponse(
            access_token=token,
            candidate=CandidateResponse.model_validate(candidate),
        )

    @staticmethod
    def issue_token(candidate: Candidate) -> TokenResponse:
        return TokenResponse(access_token=create_access_token(subject=candidate.id))
