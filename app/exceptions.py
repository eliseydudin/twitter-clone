from datetime import datetime
from typing import Any, Optional

from pydantic import Field

from app.models import Base
from app.utils import utc_now


class ErrorBase(Base):
    timestamp: datetime = Field(default_factory=utc_now)
    extra: Optional[dict] = None
    status_code: int
    message: str


class Conflict(ErrorBase):
    status_code: int = 409
    message: str = "data conflict"

    @staticmethod
    def new(field: str, value: Any):
        return Conflict(
            message=f"this {field} is already in use", extra={"value": value}
        )


class NotFound(ErrorBase):
    status_code: int = 404
    message: str = "resource not found"

    @staticmethod
    def new(what: str, value: Any):
        return Conflict(message="not found", extra={"what": what, "value": value})


class Gone(ErrorBase):
    status_code: int = 410
    message: str = "resource has been deleted"

    @staticmethod
    def new(what: str, value: Any):
        return Gone(
            message=f"{what} has been deleted from the server",
            extra={"what": what, "value": value},
        )


class Unauthorized(ErrorBase):
    status_code: int = 401
    message: str = "unauthorized"


class ErrorProxy(Exception):
    def __init__(self, error: ErrorBase) -> None:
        super().__init__()
        self.error = error
