from fastapi.routing import APIRouter

import app.crud.users as crud
from app.database import Session
from app.exceptions import Conflict
from app.models import CreateUserRequest, User

users_router = APIRouter(prefix="/users", tags=["Users"])


@users_router.post(
    "/register",
    status_code=201,
    responses={409: {"model": Conflict}},
)
async def register(request: CreateUserRequest, session: Session) -> User:
    return crud.create(session, request)


@users_router.get("/@{username}")
async def get_by_username(username: str, session: Session) -> User:
    return crud.get_by_username(username, session)
