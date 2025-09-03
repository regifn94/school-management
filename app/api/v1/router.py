from fastapi import APIRouter

# Import endpoints directly to avoid circular imports
from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.users import router as users_router
from app.api.v1.endpoints.subjects import router as subjects_router
from app.api.v1.endpoints.grades import router as grades_router
from app.api.v1.endpoints.raport import router as raport_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
api_router.include_router(users_router, prefix="/users", tags=["User Management"])
api_router.include_router(subjects_router, prefix="/subjects", tags=["Subject Management"])
api_router.include_router(grades_router, prefix="/grades", tags=["Grade Management"])
api_router.include_router(raport_router, prefix="/raport", tags=["Raport"])
