"""Assemble Candidate Profile from normalized resume (observed) + account preferences."""

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.enums import ResumeStatus
from app.models.candidate import Candidate
from app.models.normalized_resume import NormalizedResume
from app.models.resume import Resume
from app.repositories.candidate_profile_repo import (
    CandidateProfileRepository,
    SyncCandidateProfileRepository,
)
from app.schemas.candidate_profile import (
    CandidateProfileResponse,
    MergedCandidateProfile,
    ObservedProfileData,
    UserPreferencesData,
)
from app.schemas.structured_resume import IdentityData, LocationData

PROFILE_VERSION = "1.0.0"


def build_preferences_from_candidate(candidate: Candidate) -> UserPreferencesData:
    preferred_roles = [candidate.target_role] if candidate.target_role else []
    preferred_locations: list[LocationData] = []
    if candidate.preferred_location:
        # Stored as a free-text location on the candidate for now
        preferred_locations = [LocationData(city=candidate.preferred_location)]

    return UserPreferencesData(
        preferred_roles=preferred_roles,
        preferred_locations=preferred_locations,
        remote_preference=candidate.work_mode,
        employment_types=["full_time"],
        experience_level=candidate.experience_level,
        bio=candidate.bio,
    )


def build_observed_from_normalized(
    *,
    normalized_data: dict,
    unresolved_skills: list[str] | None = None,
) -> ObservedProfileData:
    payload = dict(normalized_data)
    payload["unresolved_skills"] = unresolved_skills or []
    return ObservedProfileData.model_validate(payload)


def merge_profile(
    *,
    candidate: Candidate,
    source_resume_id: UUID | None,
    observed: ObservedProfileData,
    preferences: UserPreferencesData,
) -> MergedCandidateProfile:
    # Identity: resume facts first, account name/email fill gaps (account wins on email)
    observed_identity = observed.identity
    identity = IdentityData(
        name=observed_identity.name or candidate.full_name,
        email=candidate.email or observed_identity.email,
        phone=observed_identity.phone,
        location=observed_identity.location,
        social_links=observed_identity.social_links,
    )

    summary = observed.professional_summary
    if not summary and preferences.bio:
        summary = preferences.bio

    return MergedCandidateProfile(
        candidate_id=candidate.id,
        source_resume_id=source_resume_id,
        identity=identity,
        professional_summary=summary,
        experience=observed.experience,
        skills=observed.skills,
        projects=observed.projects,
        education=observed.education,
        achievements=observed.achievements,
        certifications=observed.certifications,
        preferences=preferences,
    )


def rebuild_profile_sync(session: Session, candidate_id: UUID) -> CandidateProfileResponse:
    """Used by Celery after normalization and by preference updates."""
    candidate = session.get(Candidate, candidate_id)
    if candidate is None:
        raise NotFoundError("Candidate not found")

    resume = session.execute(
        select(Resume).where(
            Resume.candidate_id == candidate_id,
            Resume.is_active.is_(True),
            Resume.status == ResumeStatus.READY.value,
        )
    ).scalar_one_or_none()

    # Fallback: latest ready resume if none marked active
    if resume is None:
        resume = session.execute(
            select(Resume)
            .where(
                Resume.candidate_id == candidate_id,
                Resume.status == ResumeStatus.READY.value,
            )
            .order_by(Resume.updated_at.desc())
        ).scalar_one_or_none()

    preferences = build_preferences_from_candidate(candidate)
    source_resume_id: UUID | None = None
    observed = ObservedProfileData()

    if resume is not None:
        source_resume_id = resume.id
        normalized = session.execute(
            select(NormalizedResume).where(NormalizedResume.resume_id == resume.id)
        ).scalar_one_or_none()
        if normalized is not None:
            observed = build_observed_from_normalized(
                normalized_data=normalized.data,
                unresolved_skills=list(normalized.unresolved_skills or []),
            )

    profile = merge_profile(
        candidate=candidate,
        source_resume_id=source_resume_id,
        observed=observed,
        preferences=preferences,
    )

    row = SyncCandidateProfileRepository(session).upsert(
        candidate_id=candidate_id,
        source_resume_id=source_resume_id,
        observed=observed.model_dump(mode="json"),
        provided_by_user=preferences.model_dump(mode="json"),
        profile=profile.model_dump(mode="json"),
        profile_version=PROFILE_VERSION,
    )
    return _to_response(row)


class CandidateProfileService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = CandidateProfileRepository(session)

    async def get_for_candidate(self, candidate_id: UUID) -> CandidateProfileResponse:
        row = await self.repo.get_by_candidate_id(candidate_id)
        if row is None:
            raise NotFoundError("Candidate profile not available yet")
        return _to_response(row)

    async def rebuild(self, candidate_id: UUID) -> CandidateProfileResponse:
        # Rebuild uses sync helpers via run_sync on the same connection pattern —
        # for simplicity, load pieces async then upsert.
        from app.repositories.candidate_repo import CandidateRepository

        candidate = await CandidateRepository(self.session).get_active_by_id(candidate_id)
        if candidate is None:
            raise NotFoundError("Candidate not found")

        resume_result = await self.session.execute(
            select(Resume).where(
                Resume.candidate_id == candidate_id,
                Resume.is_active.is_(True),
                Resume.status == ResumeStatus.READY.value,
            )
        )
        resume = resume_result.scalar_one_or_none()
        if resume is None:
            resume_result = await self.session.execute(
                select(Resume)
                .where(
                    Resume.candidate_id == candidate_id,
                    Resume.status == ResumeStatus.READY.value,
                )
                .order_by(Resume.updated_at.desc())
            )
            resume = resume_result.scalar_one_or_none()

        preferences = build_preferences_from_candidate(candidate)
        source_resume_id: UUID | None = None
        observed = ObservedProfileData()

        if resume is not None:
            source_resume_id = resume.id
            normalized_result = await self.session.execute(
                select(NormalizedResume).where(NormalizedResume.resume_id == resume.id)
            )
            normalized = normalized_result.scalar_one_or_none()
            if normalized is not None:
                observed = build_observed_from_normalized(
                    normalized_data=normalized.data,
                    unresolved_skills=list(normalized.unresolved_skills or []),
                )

        profile = merge_profile(
            candidate=candidate,
            source_resume_id=source_resume_id,
            observed=observed,
            preferences=preferences,
        )

        existing = await self.repo.get_by_candidate_id(candidate_id)
        payload = {
            "source_resume_id": source_resume_id,
            "observed": observed.model_dump(mode="json"),
            "provided_by_user": preferences.model_dump(mode="json"),
            "profile": profile.model_dump(mode="json"),
            "profile_version": PROFILE_VERSION,
        }
        if existing is None:
            from app.models.candidate_profile import CandidateProfile

            row = await self.repo.create(
                CandidateProfile(candidate_id=candidate_id, **payload)
            )
        else:
            row = await self.repo.update(existing, payload)

        return _to_response(row)


def _to_response(row) -> CandidateProfileResponse:
    return CandidateProfileResponse(
        id=row.id,
        candidate_id=row.candidate_id,
        source_resume_id=row.source_resume_id,
        observed=ObservedProfileData.model_validate(row.observed),
        provided_by_user=UserPreferencesData.model_validate(row.provided_by_user),
        profile=MergedCandidateProfile.model_validate(row.profile),
        profile_version=row.profile_version,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )
