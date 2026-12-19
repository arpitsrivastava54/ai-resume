"""Seed the skill knowledge base.

Run from backend/:
    python -m app.scripts.seed_skills
"""

from app.db.sync_session import get_sync_db
from app.services.resume.skill_seed import seed_skills


def main() -> None:
    with get_sync_db() as session:
        counts = seed_skills(session)
    print(f"Seed complete: {counts}")


if __name__ == "__main__":
    main()
