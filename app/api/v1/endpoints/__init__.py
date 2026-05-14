from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.reminder import router as reminder_router

__all__ = ["auth_router", "reminder_router"]

