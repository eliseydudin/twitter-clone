import uuid
from datetime import timedelta
from enum import IntEnum
from typing import Optional

import pydantic as pd
import sqlmodel as sql
from pydantic.alias_generators import to_camel

from app.utils import IntDatetime, utc_now


class Base(pd.BaseModel):
    model_config = pd.ConfigDict(
        alias_generator=to_camel,
        populate_by_name=True,
        from_attributes=True,
    )


class BaseTable(sql.SQLModel):
    class Config:
        alias_generator = to_camel
        populate_by_name = True
        from_attributes = True


class PingStatus(Base):
    status: str = "ok"


class AccessLevel(IntEnum):
    USER = 128
    ADMIN = 255


class UserBase(BaseTable):
    display_name: Optional[str] = sql.Field(
        default=None,
        max_length=32,
        min_length=1,
    )
    username: str = sql.Field(
        max_length=32,
        min_length=1,
        regex=r"^[a-z]{2}[0-9]{3,5}$",
        unique=True,
    )
    bio: Optional[str] = sql.Field(
        default=None,
        max_length=256,
        min_length=1,
    )

    @property
    def name(self) -> str:
        if self.display_name is not None:
            return self.display_name

        return self.username


class UserTable(UserBase, table=True):
    id: uuid.UUID = sql.Field(default_factory=uuid.uuid4)
    pk: Optional[int] = sql.Field(
        default=None,
        primary_key=True,
        unique=True,
    )
    password: str
    enabled: bool = True
    access: AccessLevel = AccessLevel.USER


class CreateUserRequest(UserBase):
    password: str = sql.Field(
        min_length=8,
        max_length=128,
        regex=r"^(?=.*[A-Za-z])(?=.*\d).+$",
    )


class Token(Base):
    sub: uuid.UUID
    access: AccessLevel
    iat: IntDatetime = utc_now()
    exp: IntDatetime = utc_now() + timedelta(minutes=30)


class OAuth2Token(pd.BaseModel):
    access_token: str
    token_type: str = "bearer"


class User(UserBase):
    id: uuid.UUID
    access: AccessLevel
