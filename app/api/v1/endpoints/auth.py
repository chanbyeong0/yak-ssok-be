from fastapi import APIRouter, Depends, Response, status

from app.api import get_current_user
from app.models import User
from app.schemas import LogoutRequest, RefreshRequest, TokenPair, UserCreate, UserLogin, UserRead
from app.services import auth_service


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def signup(user_in: UserCreate) -> UserRead:
    user = await auth_service.signup(user_in)
    return UserRead.from_document(user)


@router.post("/login", response_model=TokenPair)
async def login(credentials: UserLogin) -> TokenPair:
    return await auth_service.login(credentials)


@router.post("/refresh", response_model=TokenPair)
async def refresh_token(payload: RefreshRequest) -> TokenPair:
    return await auth_service.refresh(payload.refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(payload: LogoutRequest) -> Response:
    await auth_service.logout(payload.refresh_token)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/me", response_model=UserRead)
async def read_me(current_user: User = Depends(get_current_user)) -> UserRead:
    return UserRead.from_document(current_user)
