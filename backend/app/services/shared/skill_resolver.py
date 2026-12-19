"""Shared skill canonicalization used by resume + job normalization."""

from dataclasses import dataclass, field
from difflib import SequenceMatcher
from uuid import UUID

from sqlalchemy.orm import Session

from app.enums import SkillMatchType
from app.repositories.skill_repo import SyncSkillRepository
from app.schemas.normalized_resume import SkillResolution
from app.services.resume.skill_seed import seed_skills
from app.utils.text_normalize import to_normalized_key

FUZZY_THRESHOLD = 0.90


@dataclass
class SkillResolver:
    session: Session
    create_missing: bool = False
    by_key: dict[str, tuple[UUID, str]] = field(default_factory=dict)
    catalog: list[tuple[str, UUID, str]] = field(default_factory=list)
    repo: SyncSkillRepository | None = None

    def __post_init__(self) -> None:
        seed_skills(self.session)
        self.repo = SyncSkillRepository(self.session)
        skills = self.repo.get_all_skills()
        aliases = self.repo.get_all_aliases()
        skill_id_to_name = {s.id: s.name for s in skills}

        self.by_key = {s.normalized_key: (s.id, s.name) for s in skills}
        for alias in aliases:
            if alias.normalized_key not in self.by_key:
                name = skill_id_to_name.get(alias.skill_id)
                if name:
                    self.by_key[alias.normalized_key] = (alias.skill_id, name)

        self.catalog = [(s.normalized_key, s.id, s.name) for s in skills]
        for alias in aliases:
            name = skill_id_to_name.get(alias.skill_id)
            if name:
                self.catalog.append((alias.normalized_key, alias.skill_id, name))

    def resolve_list(
        self,
        values: list[str],
    ) -> tuple[list[str], list[SkillResolution], list[str]]:
        resolutions: list[SkillResolution] = []
        unresolved: list[str] = []
        canonical: list[str] = []
        seen: set[UUID] = set()

        for original in values:
            resolution = self.resolve_one(original)
            resolutions.append(resolution)
            if resolution.match_type == SkillMatchType.UNRESOLVED or resolution.skill_id is None:
                if original.strip():
                    unresolved.append(original)
                continue
            if resolution.skill_id not in seen and resolution.canonical_name:
                seen.add(resolution.skill_id)
                canonical.append(resolution.canonical_name)

        return canonical, resolutions, list(dict.fromkeys(unresolved))

    def resolve_one(self, original: str) -> SkillResolution:
        assert self.repo is not None
        cleaned = original.strip()
        if not cleaned:
            return SkillResolution(
                original=original,
                match_type=SkillMatchType.UNRESOLVED,
                confidence=0.0,
            )

        key = to_normalized_key(cleaned)
        if key in self.by_key:
            skill_id, name = self.by_key[key]
            skill = self.repo.get_skill(skill_id)
            match_type = (
                SkillMatchType.EXACT
                if skill and skill.normalized_key == key
                else SkillMatchType.ALIAS
            )
            return SkillResolution(
                original=original,
                canonical_name=name,
                skill_id=skill_id,
                match_type=match_type,
                confidence=1.0,
            )

        best: tuple[float, UUID, str] | None = None
        for cand_key, skill_id, name in self.catalog:
            score = SequenceMatcher(None, key, cand_key).ratio()
            if best is None or score > best[0]:
                best = (score, skill_id, name)

        if best is not None and best[0] >= FUZZY_THRESHOLD:
            return SkillResolution(
                original=original,
                canonical_name=best[2],
                skill_id=best[1],
                match_type=SkillMatchType.FUZZY,
                confidence=round(best[0], 3),
            )

        if self.create_missing:
            skill = self.repo.create_skill(name=cleaned, normalized_key=key)
            self.by_key[key] = (skill.id, skill.name)
            self.catalog.append((key, skill.id, skill.name))
            return SkillResolution(
                original=original,
                canonical_name=skill.name,
                skill_id=skill.id,
                match_type=SkillMatchType.CREATED,
                confidence=1.0,
            )

        return SkillResolution(
            original=original,
            match_type=SkillMatchType.UNRESOLVED,
            confidence=best[0] if best else 0.0,
        )
