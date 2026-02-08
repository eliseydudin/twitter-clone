from typing import Annotated

from fastapi import Depends
from fastapi.routing import APIRouter
from fastapi.security import OAuth2PasswordRequestForm

import app.crud.users as crud
from app.database import Session
from app.exceptions import Conflict
from app.models import CreateUserRequest, OAuth2Token, Status, User

users_router = APIRouter(prefix="/users", tags=["Users"])


@users_router.post(
    "/register",
    status_code=201,
    responses={409: {"model": Conflict}},
)
async def register(request: CreateUserRequest, session: Session) -> User:
    return crud.create(session, request)


@users_router.get("/@{username}", responses=crud.responses)
async def get_by_username(username: str, session: Session) -> User:
    return User.model_validate(crud.get_by_username(username, session))


@users_router.post("/login", status_code=201, responses=crud.responses)
async def login(
    request: Annotated[OAuth2PasswordRequestForm, Depends()], session: Session
) -> OAuth2Token:
    user = crud.login_user(request, session)
    token = crud.build_token(user)
    return OAuth2Token(access_token=token)


@users_router.get("/me", responses=crud.responses)
async def me(current_user: crud.CurrentUser) -> User:
    return User.model_validate(current_user)


@users_router.delete("/", responses=crud.responses)
async def deactivate(user: crud.CurrentUser, session: Session) -> Status:
    return crud.deactivate(user, session)
