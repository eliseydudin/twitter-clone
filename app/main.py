from fastapi import FastAPI
from contextlib import asynccontextmanager

from fastapi.responses import JSONResponse, RedirectResponse

from app.models import PingStatus, User
from app.database import setup_tables
from app.exceptions import ErrorProxy
from app.routers import users_router


@asynccontextmanager
async def lifespan(_app):
    setup_tables()
    yield


app = FastAPI(lifespan=lifespan)
app.include_router(users_router)


@app.exception_handler(ErrorProxy)
async def handle_conflict(_req, proxy: ErrorProxy):
    return JSONResponse(
        proxy.error.model_dump(mode="json"),
        status_code=proxy.error.status_code,
    )


@app.get("/ping")
async def ping() -> PingStatus:
    return PingStatus()


@app.get("/@{username}", response_model=User)
async def get_by_username(username: str):
    return RedirectResponse(f"/users/@{username}")
