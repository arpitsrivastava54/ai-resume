"""Deterministic ranking — identical inputs always produce the same order."""

from dataclasses import dataclass
from uuid import UUID

from app.schemas.matching import MatchingFeatures, MatchScoreBreakdown


@dataclass
class RankedMatch:
    job_id: UUID
    match_score: float
    rank: int
    features: MatchingFeatures
    breakdown: MatchScoreBreakdown
    retrieval_distance: float | None
    scoring_config_version: str


@dataclass
class ScoredMatchInput:
    job_id: UUID
    match_score: float
    features: MatchingFeatures
    breakdown: MatchScoreBreakdown
    retrieval_distance: float | None
    scoring_config_version: str


def rank_matches(scored: list[ScoredMatchInput], *, top_n: int | None = None) -> list[RankedMatch]:
    """Sort by score desc, then retrieval_distance asc, then job_id for stability."""

    def sort_key(item: ScoredMatchInput) -> tuple:
        distance = item.retrieval_distance if item.retrieval_distance is not None else 999.0
        return (-item.match_score, distance, str(item.job_id))

    ordered = sorted(scored, key=sort_key)
    if top_n is not None:
        ordered = ordered[:top_n]

    return [
        RankedMatch(
            job_id=item.job_id,
            match_score=item.match_score,
            rank=index,
            features=item.features,
            breakdown=item.breakdown,
            retrieval_distance=item.retrieval_distance,
            scoring_config_version=item.scoring_config_version,
        )
        for index, item in enumerate(ordered, start=1)
    ]
