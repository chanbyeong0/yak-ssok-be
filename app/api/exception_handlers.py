from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.core import (
    AppError,
    INVALID_CREDENTIALS,
    INVALID_REFRESH_TOKEN,
    REMINDER_NOT_FOUND,
)


DEFAULT_ERROR_STATUS = status.HTTP_400_BAD_REQUEST

ERROR_STATUS_MAP = {
    INVALID_CREDENTIALS: status.HTTP_401_UNAUTHORIZED,
    INVALID_REFRESH_TOKEN: status.HTTP_401_UNAUTHORIZED,
    REMINDER_NOT_FOUND: status.HTTP_404_NOT_FOUND,
}


def register_exception_handlers(app: FastAPI) -> None:
    app.add_exception_handler(AppError, app_error_handler)


async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
    status_code = ERROR_STATUS_MAP.get(exc.code, DEFAULT_ERROR_STATUS)
    headers = None
    if status_code == status.HTTP_401_UNAUTHORIZED:
        headers = {"WWW-Authenticate": "Bearer"}

    return JSONResponse(
        status_code=status_code,
        content={"detail": exc.message, "code": exc.code},
        headers=headers,
    )
