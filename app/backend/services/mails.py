from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.backend.models.mails import Mails
from app.backend.models.user import User


async def get_mails(session: AsyncSession, current_user: User, limit: int, offset: int):
    mail_query = await session.execute(select(Mails).where(Mails.recipient_id == current_user.id).order_by(Mails.id.desc()).limit(limit).offset(offset))
    mails = mail_query.scalars().all()

    return mails
