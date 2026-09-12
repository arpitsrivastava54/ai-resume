from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db

# Import this in routers: `db: DbSession`
DbSession = Annotated[AsyncSession, Depends(get_db)]
