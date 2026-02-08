from sqlalchemy.exc import IntegrityError
from sqlmodel import select

from app.database import Session
from app.exceptions import Conflict, ErrorProxy, Gone, NotFound
from app.models import CreateUserRequest, User, UserTable
from app.utils import Hasher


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


def get_by_username(username: str, session: Session) -> User:
    if user := session.exec(
        select(UserTable).where(UserTable.username == username)
    ).one_or_none():
        if not user.enabled:
            raise ErrorProxy(Gone.new("user", username))

        return User.model_validate(user)

    raise ErrorProxy(NotFound.new("user", username))
