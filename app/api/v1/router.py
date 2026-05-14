from fastapi import APIRouter

from app.api.v1.endpoints import auth_router, reminder_router


api_router = APIRouter()
api_router.include_router(auth_router)
api_router.include_router(reminder_router)
