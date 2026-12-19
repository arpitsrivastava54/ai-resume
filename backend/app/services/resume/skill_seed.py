"""Starter skill knowledge base. Idempotent — safe to run multiple times."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.enums import SkillRelationType
from app.models.skill import Skill, SkillAlias, SkillRelationship
from app.utils.text_normalize import to_normalized_key

# (canonical_name, category, aliases)
_SKILLS: list[tuple[str, str, list[str]]] = [
    ("JavaScript", "language", ["JS", "Javascript", "ECMAScript"]),
    ("TypeScript", "language", ["TS", "Typescript"]),
    ("Python", "language", ["python3", "py"]),
    ("Java", "language", []),
    ("Go", "language", ["Golang", "GoLang"]),
    ("Node.js", "runtime", ["Node", "NodeJS", "Node JS", "nodejs"]),
    ("React", "frontend", ["React.js", "ReactJS", "React JS"]),
    ("React Native", "mobile", ["ReactNative", "React-Native"]),
    ("Next.js", "frontend", ["NextJS", "Next JS", "Next"]),
    ("Vue.js", "frontend", ["Vue", "VueJS", "Vue JS"]),
    ("Angular", "frontend", ["AngularJS", "Angular.js"]),
    ("Express.js", "backend", ["Express", "ExpressJS", "Express JS"]),
    ("NestJS", "backend", ["Nest.js", "Nest"]),
    ("Django", "backend", []),
    ("FastAPI", "backend", ["Fast Api", "FastAPI Framework"]),
    ("Flask", "backend", []),
    ("Spring Boot", "backend", ["SpringBoot", "Spring"]),
    ("PostgreSQL", "database", ["Postgres", "Postgre", "PSQL"]),
    ("MongoDB", "database", ["Mongo", "Mongo DB", "mongo-db"]),
    ("MySQL", "database", ["My Sql"]),
    ("Redis", "database", []),
    ("Elasticsearch", "database", ["Elastic Search", "ES"]),
    ("Docker", "devops", []),
    ("Kubernetes", "devops", ["K8s", "K8S", "Kube"]),
    ("AWS", "cloud", ["Amazon Web Services", "Amazon AWS"]),
    ("GCP", "cloud", ["Google Cloud", "Google Cloud Platform"]),
    ("Azure", "cloud", ["Microsoft Azure"]),
    ("Kafka", "messaging", ["Apache Kafka"]),
    ("RabbitMQ", "messaging", ["Rabbit MQ"]),
    ("GraphQL", "api", ["Graph QL"]),
    ("REST", "api", ["RESTful", "REST API", "Rest APIs"]),
    ("HTML", "frontend", ["HTML5"]),
    ("CSS", "frontend", ["CSS3"]),
    ("Tailwind CSS", "frontend", ["Tailwind", "TailwindCSS"]),
    ("Git", "tooling", []),
    ("Linux", "os", ["GNU/Linux"]),
]

# (source_canonical, relation, target_canonical)
_RELATIONSHIPS: list[tuple[str, str, str]] = [
    ("TypeScript", SkillRelationType.SPECIALIZATION_OF.value, "JavaScript"),
    ("React", SkillRelationType.BUILT_ON.value, "JavaScript"),
    ("React Native", SkillRelationType.RELATED_TO.value, "React"),
    ("React Native", SkillRelationType.BUILT_ON.value, "JavaScript"),
    ("Next.js", SkillRelationType.BUILT_ON.value, "React"),
    ("Express.js", SkillRelationType.BUILT_ON.value, "Node.js"),
    ("NestJS", SkillRelationType.BUILT_ON.value, "Node.js"),
    ("Vue.js", SkillRelationType.BUILT_ON.value, "JavaScript"),
    ("Angular", SkillRelationType.BUILT_ON.value, "TypeScript"),
]


def seed_skills(session: Session) -> dict[str, int]:
    """Insert missing skills/aliases/relationships. Returns counts of created rows."""
    created = {"skills": 0, "aliases": 0, "relationships": 0}
    skill_by_name: dict[str, Skill] = {}

    existing = session.execute(select(Skill)).scalars().all()
    for skill in existing:
        skill_by_name[skill.name] = skill

    for name, category, aliases in _SKILLS:
        skill = skill_by_name.get(name)
        if skill is None:
            skill = Skill(
                name=name,
                normalized_key=to_normalized_key(name),
                category=category,
            )
            session.add(skill)
            session.flush()
            skill_by_name[name] = skill
            created["skills"] += 1

        existing_alias_keys = {
            a.normalized_key
            for a in session.execute(
                select(SkillAlias).where(SkillAlias.skill_id == skill.id)
            ).scalars().all()
        }
        for alias in aliases:
            key = to_normalized_key(alias)
            if key == skill.normalized_key or key in existing_alias_keys:
                continue
            session.add(
                SkillAlias(
                    skill_id=skill.id,
                    alias=alias,
                    normalized_key=key,
                )
            )
            existing_alias_keys.add(key)
            created["aliases"] += 1

    session.flush()

    for source_name, relation, target_name in _RELATIONSHIPS:
        source = skill_by_name.get(source_name)
        target = skill_by_name.get(target_name)
        if source is None or target is None:
            continue
        exists = session.execute(
            select(SkillRelationship).where(
                SkillRelationship.source_skill_id == source.id,
                SkillRelationship.target_skill_id == target.id,
                SkillRelationship.relation_type == relation,
            )
        ).scalar_one_or_none()
        if exists is not None:
            continue
        session.add(
            SkillRelationship(
                source_skill_id=source.id,
                target_skill_id=target.id,
                relation_type=relation,
            )
        )
        created["relationships"] += 1

    session.flush()
    return created
