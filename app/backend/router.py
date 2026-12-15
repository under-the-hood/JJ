from fastapi import APIRouter

from app.backend.api.admin.users import router as admin_users
from app.backend.api.auth import router as auth
from app.backend.api.invitations import router as invitations
from app.backend.api.mails import router as mails
from app.backend.api.responses import router as responses
from app.backend.api.resumes import router as resumes
from app.backend.api.search import router as search
from app.backend.api.users import router as users
from app.backend.api.vacancies import router as vacancies

main_router = APIRouter()

main_router.include_router(users)
main_router.include_router(auth)
main_router.include_router(vacancies)
main_router.include_router(resumes)
main_router.include_router(responses)
main_router.include_router(search)
main_router.include_router(invitations)
main_router.include_router(mails)
main_router.include_router(admin_users, prefix="/admin")
