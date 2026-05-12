from app.core.error_codes import ERROR_MESSAGES


class AppError(Exception):
    def __init__(self, code: str, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(message)

    @classmethod
    def from_code(cls, code: str) -> "AppError":
        return cls(code=code, message=ERROR_MESSAGES.get(code, "Application error"))
