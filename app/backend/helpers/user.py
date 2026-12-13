from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.backend.models.user import User


async def get_user(session: AsyncSession, user_id: int) -> User:
    query = await session.execute(select(User).where(User.id == user_id))
    current_user = query.scalar_one_or_none()

    if not current_user:
        raise HTTPException(status_code=404, detail='User not found')

    return current_user
