"""Deterministic Job Match Scoring Engine.

LLM never owns the final numeric match score. Weights come from ScoringConfig
(match_v1) or the defaults below.
"""

from dataclasses import dataclass

from app.schemas.matching import MatchingFeatures, MatchScoreBreakdown
from app.schemas.resume_score import ScoreDimension

# From phase-1-implementation.md §14
DEFAULT_MATCH_WEIGHTS: dict[str, float] = {
    "required_skill_match": 0.40,
    "experience_match": 0.20,
    "role_compatibility": 0.15,
    "responsibility_relevance": 0.15,
    "domain_compatibility": 0.05,
    "location_work_mode": 0.05,
}

MATCH_SCORING_CONFIG_VERSION = "match_v1"


@dataclass(frozen=True)
class MatchScoreResult:
    match_score: float
    breakdown: MatchScoreBreakdown


def score_match(
    features: MatchingFeatures,
    *,
    weights: dict[str, float] | None = None,
) -> MatchScoreResult:
    w = _normalize_weights(weights or DEFAULT_MATCH_WEIGHTS)

    required_skill = _score_required_skills(features)
    experience = _score_experience(features)
    role = _clamp(features.semantic_signals.role_similarity * 100.0)
    responsibility = _clamp(features.semantic_signals.responsibility_similarity * 100.0)
    domain = _score_domain(features)
    location_wm = _score_constraints(features)

    dims = {
        "required_skill_match": required_skill,
        "experience_match": experience,
        "role_compatibility": (role, _role_evidence(features)),
        "responsibility_relevance": (responsibility, _resp_evidence(features)),
        "domain_compatibility": domain,
        "location_work_mode": location_wm,
    }

    parts: dict[str, ScoreDimension] = {}
    overall = 0.0
    for name, (score, evidence) in dims.items():
        weight = w[name]
        weighted = round(score * weight, 2)
        overall += weighted
        parts[name] = ScoreDimension(
            name=name,
            score=round(score, 2),
            weight=weight,
            weighted_score=weighted,
            evidence=evidence,
        )

    breakdown = MatchScoreBreakdown(**parts)
    return MatchScoreResult(
        match_score=round(min(overall, 100.0), 2),
        breakdown=breakdown,
    )


def _normalize_weights(weights: dict[str, float]) -> dict[str, float]:
    merged = {**DEFAULT_MATCH_WEIGHTS, **weights}
    total = sum(merged.values()) or 1.0
    return {key: value / total for key, value in merged.items()}


def _clamp(value: float) -> float:
    return max(0.0, min(100.0, value))


def _score_required_skills(features: MatchingFeatures) -> tuple[float, list[str]]:
    sm = features.skill_match
    # Blend required (dominant) with preferred coverage
    blended = (sm.required_coverage * 0.85) + (sm.preferred_coverage * 0.15)
    score = _clamp(blended * 100.0)
    evidence = [
        f"Required coverage {sm.required_coverage:.0%}",
        f"Preferred coverage {sm.preferred_coverage:.0%}",
    ]
    if sm.matched_skills:
        evidence.append("Matched: " + ", ".join(sm.matched_skills[:5]))
    if sm.missing_required_skills:
        evidence.append("Missing: " + ", ".join(sm.missing_required_skills[:5]))
    if sm.related_skill_hits:
        evidence.append("Related: " + ", ".join(sm.related_skill_hits[:3]))
    return score, evidence


def _score_experience(features: MatchingFeatures) -> tuple[float, list[str]]:
    em = features.experience_match
    score = _clamp(em.score * 100.0)
    if em.required_min_years is None:
        evidence = [f"{em.candidate_years} years (no min stated)"]
    else:
        evidence = [
            f"{em.candidate_years} years vs min {em.required_min_years}",
        ]
    return score, evidence


def _score_domain(features: MatchingFeatures) -> tuple[float, list[str]]:
    sim = features.semantic_signals.domain_similarity
    score = _clamp(sim * 100.0)
    return score, [f"Domain similarity {sim:.0%}"]


def _score_constraints(features: MatchingFeatures) -> tuple[float, list[str]]:
    cs = features.constraint_signals
    checks = [cs.location_match, cs.work_mode_match, cs.employment_type_match]
    score = _clamp((sum(1 for c in checks if c) / len(checks)) * 100.0)
    evidence = []
    evidence.append("Location match" if cs.location_match else "Location mismatch")
    evidence.append("Work mode match" if cs.work_mode_match else "Work mode mismatch")
    evidence.append(
        "Employment type match" if cs.employment_type_match else "Employment type mismatch"
    )
    return score, evidence


def _role_evidence(features: MatchingFeatures) -> list[str]:
    return [f"Role similarity {features.semantic_signals.role_similarity:.0%}"]


def _resp_evidence(features: MatchingFeatures) -> list[str]:
    return [
        f"Responsibility similarity {features.semantic_signals.responsibility_similarity:.0%}"
    ]
