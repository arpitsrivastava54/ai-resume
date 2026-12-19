"""Compute candidate↔job matching features (signals only — not the final score)."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.models.embeddings import CandidateEmbedding, JobEmbedding
from app.repositories.skill_repo import SyncSkillRepository
from app.schemas.candidate_profile import MergedCandidateProfile
from app.schemas.job_profile import JobProfileData
from app.schemas.matching import (
    ConstraintMatchSignals,
    ExperienceMatchSignals,
    MatchingFeatures,
    SemanticMatchSignals,
    SkillMatchSignals,
)
from app.services.resume.feature_service import compute_experience_years
from app.utils.text_normalize import to_normalized_key


def compute_matching_features(
    session: Session,
    *,
    candidate_id: UUID,
    job_id: UUID,
    candidate: MergedCandidateProfile,
    job: JobProfileData,
    candidate_embedding: CandidateEmbedding | None = None,
    job_embedding: JobEmbedding | None = None,
    profile_distance: float | None = None,
    skills_distance: float | None = None,
) -> MatchingFeatures:
    skill_match = _skill_match(session, candidate, job)
    experience_match = _experience_match(candidate, job)
    semantic = _semantic_signals(
        candidate,
        job,
        candidate_embedding=candidate_embedding,
        job_embedding=job_embedding,
        profile_distance=profile_distance,
        skills_distance=skills_distance,
    )
    constraints = _constraint_signals(candidate, job)

    return MatchingFeatures(
        candidate_id=candidate_id,
        job_id=job_id,
        skill_match=skill_match,
        experience_match=experience_match,
        semantic_signals=semantic,
        constraint_signals=constraints,
    )


def _skill_match(
    session: Session,
    candidate: MergedCandidateProfile,
    job: JobProfileData,
) -> SkillMatchSignals:
    cand_keys = {to_normalized_key(s): s for s in candidate.skills if s}
    # Include project technologies as demonstrated skills
    for project in candidate.projects:
        for tech in project.technologies:
            if tech:
                cand_keys.setdefault(to_normalized_key(tech), tech)

    reqs = job.professional_requirements
    required = list(dict.fromkeys(s for s in reqs.required_skills if s))
    preferred = list(dict.fromkeys(s for s in reqs.preferred_skills if s))

    related_map = _related_skill_keys(session, set(cand_keys.keys()))

    matched: list[str] = []
    missing: list[str] = []
    related_hits: list[str] = []
    required_hits = 0.0

    for skill in required:
        key = to_normalized_key(skill)
        if key in cand_keys:
            required_hits += 1.0
            matched.append(cand_keys[key])
        elif key in related_map:
            # Knowledge-base partial credit for related skills
            required_hits += 0.5
            related_hits.append(f"{skill}≈{related_map[key]}")
        else:
            missing.append(skill)

    preferred_hits = 0.0
    for skill in preferred:
        key = to_normalized_key(skill)
        if key in cand_keys:
            preferred_hits += 1.0
            if cand_keys[key] not in matched:
                matched.append(cand_keys[key])
        elif key in related_map:
            preferred_hits += 0.5
            label = f"{skill}≈{related_map[key]}"
            if label not in related_hits:
                related_hits.append(label)

    required_coverage = (required_hits / len(required)) if required else 1.0
    preferred_coverage = (preferred_hits / len(preferred)) if preferred else 1.0

    return SkillMatchSignals(
        required_coverage=round(min(required_coverage, 1.0), 4),
        preferred_coverage=round(min(preferred_coverage, 1.0), 4),
        matched_skills=matched,
        missing_required_skills=missing,
        related_skill_hits=related_hits,
    )


def _related_skill_keys(session: Session, candidate_keys: set[str]) -> dict[str, str]:
    """Map normalized job-skill key → candidate skill name via SkillRelationship edges."""
    if not candidate_keys:
        return {}

    skill_repo = SyncSkillRepository(session)
    all_skills = skill_repo.get_all_skills()
    by_key = {s.normalized_key: s for s in all_skills}
    by_id = {s.id: s for s in all_skills}

    candidate_ids = {
        by_key[key].id for key in candidate_keys if key in by_key
    }
    if not candidate_ids:
        return {}

    # Collect neighbors of candidate skills
    related: dict[str, str] = {}
    for skill_id in candidate_ids:
        cand_skill = by_id[skill_id]
        for rel in skill_repo.list_relationships_for(skill_id):
            other_id = (
                rel.target_skill_id
                if rel.source_skill_id == skill_id
                else rel.source_skill_id
            )
            other = by_id.get(other_id)
            if other is None:
                continue
            related.setdefault(other.normalized_key, cand_skill.name)

    # Only return keys that are NOT already exact candidate skills
    return {k: v for k, v in related.items() if k not in candidate_keys}


def _experience_match(
    candidate: MergedCandidateProfile,
    job: JobProfileData,
) -> ExperienceMatchSignals:
    years = compute_experience_years(candidate)
    min_years = job.professional_requirements.experience.min_years

    if min_years is None:
        score = 1.0
    elif years >= min_years:
        score = 1.0
    elif years >= min_years - 1.0:
        score = 0.7
    elif years >= min_years - 2.0:
        score = 0.4
    else:
        score = 0.1

    return ExperienceMatchSignals(
        candidate_years=years,
        required_min_years=min_years,
        score=score,
    )


def _semantic_signals(
    candidate: MergedCandidateProfile,
    job: JobProfileData,
    *,
    candidate_embedding: CandidateEmbedding | None,
    job_embedding: JobEmbedding | None,
    profile_distance: float | None,
    skills_distance: float | None,
) -> SemanticMatchSignals:
    profile_sim = _distance_to_similarity(profile_distance)
    skills_sim = _distance_to_similarity(skills_distance)

    # When distances weren't passed but embeddings exist, leave zeros —
    # pipeline always supplies distances from retrieval for vector path.
    if profile_sim == 0.0 and candidate_embedding is not None and job_embedding is not None:
        # Prefer explicit distances; embeddings alone aren't re-scored in Python here.
        pass

    domain_sim = _domain_similarity(candidate, job)
    # Role/responsibility share the job-vs-profile embedding signal in V1
    return SemanticMatchSignals(
        role_similarity=profile_sim,
        responsibility_similarity=profile_sim,
        profile_similarity=profile_sim,
        skills_similarity=skills_sim,
        domain_similarity=domain_sim,
    )


def _domain_similarity(
    candidate: MergedCandidateProfile,
    job: JobProfileData,
) -> float:
    job_domains = {to_normalized_key(d) for d in job.domains if d}
    if not job_domains:
        return 0.5  # neutral when job has no domain tags

    cand_domains = {
        to_normalized_key(d) for d in candidate.preferences.preferred_domains if d
    }
    # Heuristic: also treat experience titles/companies as weak domain hints via prefs only
    if not cand_domains:
        return 0.5

    overlap = len(cand_domains & job_domains)
    return round(overlap / len(job_domains), 4)


def _constraint_signals(
    candidate: MergedCandidateProfile,
    job: JobProfileData,
) -> ConstraintMatchSignals:
    prefs = candidate.preferences
    info = job.job_information

    work_mode_match = True
    remote_pref = (prefs.remote_preference or "").strip().lower()
    job_mode = (info.work_mode or "").strip().lower()
    if remote_pref and job_mode:
        if remote_pref == job_mode:
            work_mode_match = True
        elif remote_pref == "hybrid" or job_mode == "hybrid":
            work_mode_match = True
        else:
            work_mode_match = remote_pref == job_mode

    employment_type_match = True
    if prefs.employment_types and info.employment_type:
        allowed = {to_normalized_key(t) for t in prefs.employment_types}
        employment_type_match = to_normalized_key(info.employment_type) in allowed

    location_match = True
    if prefs.preferred_locations and info.location:
        location_match = _soft_location_match(prefs.preferred_locations, info.location)

    return ConstraintMatchSignals(
        location_match=location_match,
        work_mode_match=work_mode_match,
        employment_type_match=employment_type_match,
    )


def _soft_location_match(preferred, job_location) -> bool:
    job_parts = {
        (job_location.city or "").strip().lower(),
        (job_location.state or "").strip().lower(),
        (job_location.country or "").strip().lower(),
    }
    job_parts.discard("")
    if not job_parts:
        return True
    for loc in preferred:
        cand_parts = {
            (loc.city or "").strip().lower(),
            (loc.state or "").strip().lower(),
            (loc.country or "").strip().lower(),
        }
        cand_parts.discard("")
        if cand_parts & job_parts:
            return True
    return False


def _distance_to_similarity(distance: float | None) -> float:
    if distance is None:
        return 0.0
    # Cosine distance in [0, 2] → similarity in [0, 1]
    return round(max(0.0, min(1.0, 1.0 - float(distance))), 4)
