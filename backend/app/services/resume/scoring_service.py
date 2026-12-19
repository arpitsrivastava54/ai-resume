"""Deterministic Resume Scoring Engine.

LLM never owns the final numeric score. Weights come from ScoringConfig.
"""

from dataclasses import dataclass

from app.schemas.features import CandidateFeaturesData
from app.schemas.resume_score import ResumeScoreBreakdown, ScoreDimension

DEFAULT_WEIGHTS: dict[str, float] = {
    "skills": 0.25,
    "experience": 0.25,
    "projects": 0.15,
    "achievements": 0.15,
    "education": 0.05,
    "ats_structure": 0.10,
    "completeness": 0.05,
}

SCORING_CONFIG_VERSION = "resume_v1"


@dataclass(frozen=True)
class ScoreResult:
    overall_score: float
    breakdown: ResumeScoreBreakdown
    strengths: list[str]
    weaknesses: list[str]
    suggestions: list[str]


def score_resume(
    features: CandidateFeaturesData,
    *,
    weights: dict[str, float] | None = None,
) -> ScoreResult:
    w = _normalize_weights(weights or DEFAULT_WEIGHTS)
    det = features.deterministic
    sem = features.semantic

    skills = _score_skills(det, sem)
    experience = _score_experience(det, sem)
    projects = _score_projects(det, sem)
    achievements = _score_achievements(det, sem)
    education = _score_education(det)
    ats = _score_ats(det, sem)
    completeness = _score_completeness(det)

    dims = {
        "skills": skills,
        "experience": experience,
        "projects": projects,
        "achievements": achievements,
        "education": education,
        "ats_structure": ats,
        "completeness": completeness,
    }

    breakdown_parts: dict[str, ScoreDimension] = {}
    overall = 0.0
    for name, (score, evidence) in dims.items():
        weight = w[name]
        weighted = round(score * weight, 2)
        overall += weighted
        breakdown_parts[name] = ScoreDimension(
            name=name,
            score=round(score, 2),
            weight=weight,
            weighted_score=weighted,
            evidence=evidence,
        )

    breakdown = ResumeScoreBreakdown(**breakdown_parts)
    strengths, weaknesses, suggestions = _derive_insights(breakdown_parts)

    return ScoreResult(
        overall_score=round(min(overall, 100.0), 2),
        breakdown=breakdown,
        strengths=strengths,
        weaknesses=weaknesses,
        suggestions=suggestions,
    )


def _normalize_weights(weights: dict[str, float]) -> dict[str, float]:
    merged = {**DEFAULT_WEIGHTS, **weights}
    total = sum(merged.values()) or 1.0
    return {key: value / total for key, value in merged.items()}


def _clamp(value: float) -> float:
    return max(0.0, min(100.0, value))


def _score_skills(det, sem) -> tuple[float, list[str]]:
    base = min(det.skill_count * 8.0, 70.0)
    depth_bonus = sem.technical_depth * 25.0
    score = _clamp(base + depth_bonus)
    evidence = [f"{det.skill_count} skills listed"]
    if sem.technical_depth >= 0.7:
        evidence.append("Strong technical depth signal")
    return score, evidence


def _score_experience(det, sem) -> tuple[float, list[str]]:
    years = det.experience_years
    if years <= 0:
        base = 20.0
    elif years < 1:
        base = 40.0
    elif years < 3:
        base = 65.0
    elif years < 5:
        base = 80.0
    else:
        base = 90.0
    specificity_bonus = sem.specificity * 10.0
    score = _clamp(base + specificity_bonus)
    evidence = [f"{years} years of experience inferred"]
    return score, evidence


def _score_projects(det, sem) -> tuple[float, list[str]]:
    if not det.has_projects:
        return 25.0, ["No projects listed"]
    base = min(40.0 + det.project_count * 15.0, 85.0)
    score = _clamp(base + sem.specificity * 10.0)
    return score, [f"{det.project_count} projects listed"]


def _score_achievements(det, sem) -> tuple[float, list[str]]:
    if not det.has_achievements and not det.has_metrics:
        return 30.0, ["Few measurable achievements found"]
    base = 40.0
    base += min(det.achievement_count * 12.0, 35.0)
    base += min(det.metric_count * 5.0, 15.0)
    base += sem.impact_strength * 10.0
    evidence = []
    if det.achievement_count:
        evidence.append(f"{det.achievement_count} achievements")
    if det.metric_count:
        evidence.append(f"{det.metric_count} metric mentions")
    return _clamp(base), evidence or ["Impact signals present"]


def _score_education(det) -> tuple[float, list[str]]:
    if det.education_count == 0:
        return 40.0, ["Education section missing"]
    score = min(70.0 + det.education_count * 10.0, 95.0)
    return score, [f"{det.education_count} education entries"]


def _score_ats(det, sem) -> tuple[float, list[str]]:
    score = 50.0
    evidence: list[str] = []
    if det.has_contact_email:
        score += 15.0
        evidence.append("Email present")
    if det.has_contact_phone:
        score += 10.0
        evidence.append("Phone present")
    if det.has_summary:
        score += 10.0
        evidence.append("Summary present")
    if det.skill_count >= 5:
        score += 10.0
        evidence.append("Skill section populated")
    score += sem.specificity * 5.0
    return _clamp(score), evidence or ["Basic structure checked"]


def _score_completeness(det) -> tuple[float, list[str]]:
    checks = [
        det.has_summary,
        det.skill_count > 0,
        det.experience_years > 0 or det.skill_count > 0,
        det.has_projects or det.education_count > 0,
        det.has_contact_email or det.has_contact_phone,
        det.education_count > 0,
        det.has_achievements or det.has_metrics,
    ]
    filled = sum(1 for c in checks if c)
    score = _clamp((filled / len(checks)) * 100.0)
    return score, [f"{filled}/{len(checks)} completeness checks passed"]


def _derive_insights(
    dims: dict[str, ScoreDimension],
) -> tuple[list[str], list[str], list[str]]:
    strengths: list[str] = []
    weaknesses: list[str] = []
    suggestions: list[str] = []

    for name, dim in dims.items():
        label = name.replace("_", " ")
        if dim.score >= 80:
            strengths.append(f"Strong {label} ({dim.score:.0f})")
        elif dim.score < 55:
            weaknesses.append(f"Weak {label} ({dim.score:.0f})")
            if name == "projects":
                suggestions.append("Add 1–2 concrete projects with technologies used.")
            elif name == "achievements":
                suggestions.append("Quantify impact with metrics (%, latency, users, revenue).")
            elif name == "skills":
                suggestions.append("Expand skills with evidence from experience/projects.")
            elif name == "ats_structure":
                suggestions.append("Ensure contact info, summary, and clear section headings.")
            elif name == "completeness":
                suggestions.append("Fill missing core sections: summary, experience, education.")

    return strengths[:5], weaknesses[:5], suggestions[:5]
