"""Job retrieval: hard eligibility filters → vector (or skill-overlap) top-K."""

from dataclasses import dataclass
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.enums import JobStatus, WorkMode
from app.models.job import Job
from app.models.job_profile import JobProfile
from app.repositories.embedding_repo import SyncEmbeddingRepository
from app.schemas.candidate_profile import MergedCandidateProfile
from app.schemas.job_profile import JobProfileData
from app.services.resume.feature_service import compute_experience_years
from app.utils.text_normalize import to_normalized_key


@dataclass(frozen=True)
class RetrievedJob:
    job_id: UUID
    profile_distance: float | None
    skills_distance: float | None
    retrieval_method: str  # "vector" | "skill_overlap"


def retrieve_candidate_jobs(
    session: Session,
    candidate_id: UUID,
    profile: MergedCandidateProfile,
    *,
    top_k: int | None = None,
) -> list[RetrievedJob]:
    """Filter eligible READY jobs, then retrieve top-K by semantic similarity."""
    settings = get_settings()
    limit = top_k if top_k is not None else settings.resume_retrieval_top_k

    eligible = list_eligible_job_ids(session, profile)
    if not eligible:
        return []

    emb_repo = SyncEmbeddingRepository(session)
    vector_hits = emb_repo.retrieve_jobs_by_profile_similarity(
        candidate_id,
        top_k=limit,
        job_ids=eligible,
    )
    if vector_hits:
        return [
            RetrievedJob(
                job_id=job_id,
                profile_distance=profile_dist,
                skills_distance=skills_dist,
                retrieval_method="vector",
            )
            for job_id, profile_dist, skills_dist in vector_hits
        ]

    # Embedding unavailable → rule-based skill overlap fallback
    return _retrieve_by_skill_overlap(session, profile, eligible, limit)


def list_eligible_job_ids(
    session: Session,
    profile: MergedCandidateProfile,
) -> list[UUID]:
    """Apply hard filters against READY jobs that have a JobProfile."""
    rows = session.execute(
        select(Job.id, JobProfile.data)
        .join(JobProfile, JobProfile.job_id == Job.id)
        .where(Job.status == JobStatus.READY.value)
    ).all()

    candidate_years = compute_experience_years(profile)
    prefs = profile.preferences
    eligible: list[UUID] = []

    for job_id, data in rows:
        try:
            job_profile = JobProfileData.model_validate(data)
        except Exception:
            continue
        if _passes_hard_filters(profile, job_profile, candidate_years, prefs):
            eligible.append(job_id)

    return eligible


def _passes_hard_filters(
    candidate: MergedCandidateProfile,
    job: JobProfileData,
    candidate_years: float,
    prefs,
) -> bool:
    info = job.job_information
    reqs = job.professional_requirements

    # Experience: allow at most 1 year under the stated minimum
    min_years = reqs.experience.min_years
    if min_years is not None and candidate_years < (min_years - 1.0):
        return False

    # Work mode: remote-only candidates should not see pure onsite roles
    remote_pref = (prefs.remote_preference or "").strip().lower()
    job_mode = (info.work_mode or "").strip().lower()
    if remote_pref == WorkMode.REMOTE.value and job_mode == WorkMode.ONSITE.value:
        return False
    if remote_pref == WorkMode.ONSITE.value and job_mode == WorkMode.REMOTE.value:
        return False

    # Employment type: only enforce when the candidate listed preferences
    if prefs.employment_types and info.employment_type:
        allowed = {to_normalized_key(t) for t in prefs.employment_types}
        if to_normalized_key(info.employment_type) not in allowed:
            return False

    # Location: only enforce when candidate listed preferred locations AND job has one
    if prefs.preferred_locations and info.location:
        if not _location_compatible(prefs.preferred_locations, info.location):
            return False

    return True


def _location_compatible(preferred, job_location) -> bool:
    job_city = (job_location.city or "").strip().lower()
    job_state = (job_location.state or "").strip().lower()
    job_country = (job_location.country or "").strip().lower()

    for loc in preferred:
        city = (loc.city or "").strip().lower()
        state = (loc.state or "").strip().lower()
        country = (loc.country or "").strip().lower()
        # Match on the most specific field the candidate provided
        if city and job_city and city == job_city:
            return True
        if state and job_state and state == job_state and not city:
            return True
        if country and job_country and country == job_country and not city and not state:
            return True
        # Prefer remote-ish: empty job location fields treated as flexible
        if not job_city and not job_state and not job_country:
            return True
    return False


def _retrieve_by_skill_overlap(
    session: Session,
    profile: MergedCandidateProfile,
    eligible: list[UUID],
    top_k: int,
) -> list[RetrievedJob]:
    candidate_skills = {to_normalized_key(s) for s in profile.skills if s}
    if not candidate_skills:
        # No signal — return eligible jobs in stable id order
        return [
            RetrievedJob(
                job_id=job_id,
                profile_distance=None,
                skills_distance=None,
                retrieval_method="skill_overlap",
            )
            for job_id in sorted(eligible, key=str)[:top_k]
        ]

    rows = session.execute(
        select(JobProfile.job_id, JobProfile.data).where(JobProfile.job_id.in_(eligible))
    ).all()

    scored: list[tuple[UUID, float]] = []
    for job_id, data in rows:
        try:
            job_profile = JobProfileData.model_validate(data)
        except Exception:
            continue
        reqs = job_profile.professional_requirements
        job_skills = {
            to_normalized_key(s)
            for s in (reqs.required_skills + reqs.preferred_skills)
            if s
        }
        if not job_skills:
            overlap = 0.0
        else:
            overlap = len(candidate_skills & job_skills) / len(job_skills)
        # Convert overlap to a pseudo-distance (higher overlap → lower distance)
        scored.append((job_id, 1.0 - overlap))

    scored.sort(key=lambda item: (item[1], str(item[0])))
    return [
        RetrievedJob(
            job_id=job_id,
            profile_distance=distance,
            skills_distance=distance,
            retrieval_method="skill_overlap",
        )
        for job_id, distance in scored[:top_k]
    ]
