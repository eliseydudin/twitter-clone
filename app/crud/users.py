import uuid
from typing import Annotated, Any

import jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.database import Session
from app.exceptions import Conflict, ErrorProxy, Gone, NotFound, Unauthorized
from app.models import CreateUserRequest, Status, Token, User, UserTable
from app.utils import Hasher, settings

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login")
oauth2_scheme.make_not_authenticated_error = lambda: ErrorProxy(Unauthorized())  # type: ignore


def create(session: Session, request: CreateUserRequest) -> User:
    try:
        db_user = UserTable.model_validate(request)
        db_user.password = Hasher.hash(db_user.password)

        session.add(db_user)
        session.commit()
        session.refresh(db_user)

        return User.model_validate(db_user)
    except IntegrityError:
        raise ErrorProxy(Conflict.new("username", request.username))


def get_by_username(username: str, session: Session) -> UserTable:
    if user := session.exec(
        select(UserTable).where(UserTable.username == username)
    ).one_or_none():
        if not user.enabled:
            raise ErrorProxy(Gone.new("user", username))

        return user

    raise ErrorProxy(NotFound.new("user", username))


def get_by_id(id: uuid.UUID, session: Session) -> UserTable:
    if user := session.exec(select(UserTable).where(UserTable.id == id)).one_or_none():
        if not user.enabled:
            raise ErrorProxy(Gone.new("user", id))

        return user

    raise ErrorProxy(NotFound.new("user", id))


def login_user(req: OAuth2PasswordRequestForm, session: Session) -> UserTable:
    user = get_by_username(req.username, session)

    if Hasher.verify(req.password, user.password):
        return user

    raise ErrorProxy(Unauthorized())


def build_token(user: UserTable) -> str:
    token = Token(access=user.access, sub=user.id)
    return jwt.encode(token.model_dump(mode="json"), key=settings.secret_key)


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    session: Session,
) -> UserTable:
    try:
        payload = Token.model_validate(
            jwt.decode(
                token,
                settings.secret_key,
                algorithms=["HS256"],
            )
        )
    except jwt.InvalidTokenError:
        raise ErrorProxy(Unauthorized())

    user = get_by_id(payload.sub, session)

    if not user.enabled:
        raise ErrorProxy(Gone.new("user", user.id))

    return user


CurrentUser = Annotated[UserTable, Depends(get_current_user)]


def deactivate(user: CurrentUser, session: Session) -> Status:
    user.enabled = False
    session.add(user)
    session.commit()

    return Status()


responses: dict[int | str, dict[str, Any]] = {
    410: {"model": Gone},
    401: {"model": Unauthorized},
    404: {"model": NotFound},
}
