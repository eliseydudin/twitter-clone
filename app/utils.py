import json
from datetime import UTC, datetime
from typing import Annotated, Any

from pwdlib import PasswordHash
from pydantic import BaseModel, PlainSerializer, PostgresDsn
from pydantic_settings import BaseSettings


class JSONEncoder(json.JSONEncoder):
    def default(self, o: Any) -> Any:
        if isinstance(o, BaseModel):
            return o.model_dump(mode="json")

        return super().default(o)


def json_serializer(obj: Any):
    return json.dumps(obj, ensure_ascii=False, cls=JSONEncoder)


class Hasher:
    password_hasher = PasswordHash.recommended()

    @staticmethod
    def hash(password: str) -> str:
        return Hasher.password_hasher.hash(password)

    @staticmethod
    def verify(password: str, original: str) -> bool:
        return Hasher.password_hasher.verify(password, original)


def utc_now() -> datetime:
    return datetime.now(UTC)


def serialize_datetime_as_int(dt: datetime) -> int:
    return int(dt.timestamp())


IntDatetime = Annotated[datetime, PlainSerializer(serialize_datetime_as_int)]


class AppSettings(BaseSettings):
    psql_url: PostgresDsn
    secret_key: str


settings = AppSettings()  # type: ignore
