from fastapi import APIRouter, Depends, Query

import app.backend.services.mails as mail_service
from app.backend.database.database import session_dep
from app.backend.dependencies.user import check_user
from app.backend.models.user import User

router = APIRouter(prefix="/mails", tags=["Mails"])


@router.get("/my")
async def get_mails(session: session_dep, current_user: User = Depends(check_user), limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0)):
    mails = await mail_service.get_mails(session=session, current_user=current_user, limit=limit, offset=offset)
    return {"mails": mails}
