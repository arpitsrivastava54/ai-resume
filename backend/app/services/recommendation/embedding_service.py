"""Create and store semantic embeddings. Signals only — not final match decisions."""

import hashlib
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.exceptions import NotFoundError, ProcessingError
from app.models.candidate_profile import CandidateProfile
from app.models.embeddings import EMBEDDING_DIMENSIONS, CandidateEmbedding, JobEmbedding
from app.models.job_profile import JobProfile
from app.schemas.candidate_profile import MergedCandidateProfile
from app.schemas.job_profile import JobProfileData
from app.services.llm.openai_client import get_openai_client

EMBEDDING_VERSION = "1.0.0"


def build_candidate_profile_text(profile: MergedCandidateProfile) -> str:
    parts: list[str] = []
    if profile.professional_summary:
        parts.append(profile.professional_summary)
    roles = [e.title for e in profile.experience if e.title]
    if roles:
        parts.append("Roles: " + ", ".join(roles))
    if profile.skills:
        parts.append("Skills: " + ", ".join(profile.skills))
    for project in profile.projects[:5]:
        bit = project.name or ""
        if project.description:
            bit = f"{bit}: {project.description}".strip(": ")
        if project.technologies:
            bit = f"{bit} [{', '.join(project.technologies)}]"
        if bit:
            parts.append(bit)
    prefs = profile.preferences.preferred_roles
    if prefs:
        parts.append("Target roles: " + ", ".join(prefs))
    return "\n".join(parts).strip() or "Candidate profile"


def build_candidate_skills_text(profile: MergedCandidateProfile) -> str:
    skills = profile.skills[:]
    for project in profile.projects:
        skills.extend(project.technologies)
    # Preserve order, drop empties/dupes
    unique = list(dict.fromkeys(s.strip() for s in skills if s and s.strip()))
    return ", ".join(unique) if unique else "No skills listed"


def build_job_text(profile: JobProfileData) -> str:
    info = profile.job_information
    parts: list[str] = []
    if info.title:
        parts.append(info.title)
    if info.company:
        parts.append(f"Company: {info.company}")
    if profile.domains:
        parts.append("Domains: " + ", ".join(profile.domains))
    if profile.responsibilities:
        parts.append("Responsibilities: " + "; ".join(profile.responsibilities[:12]))
    if info.description:
        # Cap very long JDs for embedding input cost/latency
        parts.append(info.description[:2500])
    return "\n".join(parts).strip() or "Job profile"


def build_job_skills_text(profile: JobProfileData) -> str:
    reqs = profile.professional_requirements
    skills = list(reqs.required_skills) + list(reqs.preferred_skills)
    unique = list(dict.fromkeys(s.strip() for s in skills if s and s.strip()))
    return ", ".join(unique) if unique else "No skills listed"


def _content_hash(*texts: str) -> str:
    joined = "\n---\n".join(texts)
    return hashlib.sha256(joined.encode("utf-8")).hexdigest()


def embed_texts(texts: list[str]) -> tuple[list[list[float]], str]:
    settings = get_settings()
    model = settings.openai_embedding_model
    client = get_openai_client()
    try:
        response = client.embeddings.create(model=model, input=texts)
    except Exception as exc:
        raise ProcessingError(
            "Failed to create embeddings",
            details={"reason": str(exc)},
        ) from exc

    # Ensure order matches input
    vectors = [item.embedding for item in sorted(response.data, key=lambda x: x.index)]
    if len(vectors) != len(texts):
        raise ProcessingError("Embedding API returned unexpected vector count")
    return vectors, model


def upsert_candidate_embeddings(session: Session, candidate_id: UUID) -> CandidateEmbedding:
    profile_row = session.execute(
        select(CandidateProfile).where(CandidateProfile.candidate_id == candidate_id)
    ).scalar_one_or_none()
    if profile_row is None:
        raise NotFoundError("Candidate profile not available yet")

    profile = MergedCandidateProfile.model_validate(profile_row.profile)
    profile_text = build_candidate_profile_text(profile)
    skills_text = build_candidate_skills_text(profile)
    digest = _content_hash(profile_text, skills_text, EMBEDDING_VERSION)

    existing = session.execute(
        select(CandidateEmbedding).where(CandidateEmbedding.candidate_id == candidate_id)
    ).scalar_one_or_none()
    if existing is not None and existing.content_hash == digest:
        return existing

    vectors, model = embed_texts([profile_text, skills_text])
    if existing is None:
        row = CandidateEmbedding(
            candidate_id=candidate_id,
            source_resume_id=profile_row.source_resume_id,
            profile_embedding=vectors[0],
            skills_embedding=vectors[1],
            profile_text=profile_text,
            skills_text=skills_text,
            content_hash=digest,
            model_used=model,
            dimensions=EMBEDDING_DIMENSIONS,
        )
        session.add(row)
        session.flush()
        session.refresh(row)
        return row

    existing.source_resume_id = profile_row.source_resume_id
    existing.profile_embedding = vectors[0]
    existing.skills_embedding = vectors[1]
    existing.profile_text = profile_text
    existing.skills_text = skills_text
    existing.content_hash = digest
    existing.model_used = model
    existing.dimensions = EMBEDDING_DIMENSIONS
    session.flush()
    session.refresh(existing)
    return existing


def upsert_job_embeddings(session: Session, job_id: UUID) -> JobEmbedding:
    profile_row = session.execute(
        select(JobProfile).where(JobProfile.job_id == job_id)
    ).scalar_one_or_none()
    if profile_row is None:
        raise NotFoundError("Job profile not available yet")

    profile = JobProfileData.model_validate(profile_row.data)
    job_text = build_job_text(profile)
    skills_text = build_job_skills_text(profile)
    digest = _content_hash(job_text, skills_text, EMBEDDING_VERSION)

    existing = session.execute(
        select(JobEmbedding).where(JobEmbedding.job_id == job_id)
    ).scalar_one_or_none()
    if existing is not None and existing.content_hash == digest:
        return existing

    vectors, model = embed_texts([job_text, skills_text])
    if existing is None:
        row = JobEmbedding(
            job_id=job_id,
            job_embedding=vectors[0],
            skills_embedding=vectors[1],
            job_text=job_text,
            skills_text=skills_text,
            content_hash=digest,
            model_used=model,
            dimensions=EMBEDDING_DIMENSIONS,
        )
        session.add(row)
        session.flush()
        session.refresh(row)
        return row

    existing.job_embedding = vectors[0]
    existing.skills_embedding = vectors[1]
    existing.job_text = job_text
    existing.skills_text = skills_text
    existing.content_hash = digest
    existing.model_used = model
    existing.dimensions = EMBEDDING_DIMENSIONS
    session.flush()
    session.refresh(existing)
    return existing
