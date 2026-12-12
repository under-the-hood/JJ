from fastapi import Depends, HTTPException

from app.backend.database.database import session_dep
from app.backend.dependencies.auth import get_user_token
from app.backend.models.user import Role
from app.backend.helpers.user import get_user


async def check_admin(session: session_dep, admin_id: int = Depends(get_user_token)):
    current_admin = await get_user(session, admin_id)

    if current_admin.role != Role.admin:
        raise HTTPException(status_code=403, detail='You are not an admin')

    return current_admin


async def check_user(session: session_dep, user_id: int = Depends(get_user_token)):
    return await get_user(session, user_id)


async def check_user_by_id(session: session_dep, user_id: int):
    return await get_user(session, user_id)
