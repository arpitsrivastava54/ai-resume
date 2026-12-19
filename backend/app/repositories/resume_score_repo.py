from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import Session

from app.models.resume_score import ResumeScore
from app.models.scoring_config import ScoringConfig
from app.repositories.base_repo import BaseRepository


class ResumeScoreRepository(BaseRepository[ResumeScore]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, ResumeScore)

    async def get_by_candidate_id(self, candidate_id: UUID) -> ResumeScore | None:
        result = await self.session.execute(
            select(ResumeScore).where(ResumeScore.candidate_id == candidate_id)
        )
        return result.scalar_one_or_none()


class SyncResumeScoreRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_candidate_id(self, candidate_id: UUID) -> ResumeScore | None:
        return self.session.execute(
            select(ResumeScore).where(ResumeScore.candidate_id == candidate_id)
        ).scalar_one_or_none()

    def upsert(
        self,
        *,
        candidate_id: UUID,
        source_resume_id: UUID | None,
        overall_score: float,
        breakdown: dict,
        strengths: list,
        weaknesses: list,
        suggestions: list,
        explanation: str | None,
        scoring_config_version: str,
        feature_version: str,
    ) -> ResumeScore:
        existing = self.get_by_candidate_id(candidate_id)
        if existing is None:
            row = ResumeScore(
                candidate_id=candidate_id,
                source_resume_id=source_resume_id,
                overall_score=overall_score,
                breakdown=breakdown,
                strengths=strengths,
                weaknesses=weaknesses,
                suggestions=suggestions,
                explanation=explanation,
                scoring_config_version=scoring_config_version,
                feature_version=feature_version,
            )
            self.session.add(row)
            self.session.flush()
            self.session.refresh(row)
            return row

        existing.source_resume_id = source_resume_id
        existing.overall_score = overall_score
        existing.breakdown = breakdown
        existing.strengths = strengths
        existing.weaknesses = weaknesses
        existing.suggestions = suggestions
        existing.explanation = explanation
        existing.scoring_config_version = scoring_config_version
        existing.feature_version = feature_version
        self.session.flush()
        self.session.refresh(existing)
        return existing


class SyncScoringConfigRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_active(self) -> ScoringConfig | None:
        return self.session.execute(
            select(ScoringConfig).where(ScoringConfig.is_active.is_(True))
        ).scalar_one_or_none()

    def ensure_default(
        self,
        *,
        version: str,
        weights: dict,
        name: str = "Default Resume Scoring",
        activate: bool = True,
    ) -> ScoringConfig:
        existing = self.session.execute(
            select(ScoringConfig).where(ScoringConfig.version == version)
        ).scalar_one_or_none()
        if existing is not None:
            if activate and not existing.is_active:
                # Only toggle active within the same named family (resume vs match)
                for row in self.session.execute(select(ScoringConfig)).scalars().all():
                    if row.name == existing.name:
                        row.is_active = row.id == existing.id
                self.session.flush()
            return existing

        if activate:
            for row in self.session.execute(select(ScoringConfig)).scalars().all():
                if row.name == name:
                    row.is_active = False

        config = ScoringConfig(
            name=name,
            version=version,
            weights=weights,
            is_active=activate,
        )
        self.session.add(config)
        self.session.flush()
        self.session.refresh(config)
        return config

    def get_or_create(
        self,
        *,
        version: str,
        weights: dict,
        name: str,
    ) -> ScoringConfig:
        """Create a versioned config without flipping unrelated active flags."""
        return self.ensure_default(
            version=version,
            weights=weights,
            name=name,
            activate=False,
        )
