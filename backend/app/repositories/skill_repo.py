from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.skill import Skill, SkillAlias, SkillRelationship


class SyncSkillRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get_all_skills(self) -> list[Skill]:
        return list(self.session.execute(select(Skill)).scalars().all())

    def get_all_aliases(self) -> list[SkillAlias]:
        return list(self.session.execute(select(SkillAlias)).scalars().all())

    def get_by_normalized_key(self, key: str) -> Skill | None:
        return self.session.execute(
            select(Skill).where(Skill.normalized_key == key)
        ).scalar_one_or_none()

    def get_by_alias_key(self, key: str) -> Skill | None:
        alias = self.session.execute(
            select(SkillAlias).where(SkillAlias.normalized_key == key)
        ).scalar_one_or_none()
        if alias is None:
            return None
        return self.session.get(Skill, alias.skill_id)

    def get_skill(self, skill_id: UUID) -> Skill | None:
        return self.session.get(Skill, skill_id)

    def create_skill(self, *, name: str, normalized_key: str, category: str | None = None) -> Skill:
        skill = Skill(name=name, normalized_key=normalized_key, category=category)
        self.session.add(skill)
        self.session.flush()
        self.session.refresh(skill)
        return skill

    def list_relationships_for(self, skill_id: UUID) -> list[SkillRelationship]:
        return list(
            self.session.execute(
                select(SkillRelationship).where(
                    (SkillRelationship.source_skill_id == skill_id)
                    | (SkillRelationship.target_skill_id == skill_id)
                )
            ).scalars().all()
        )
