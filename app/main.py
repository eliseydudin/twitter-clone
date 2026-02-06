from fastapi import FastAPI

from app.models import PingStatus

app = FastAPI()


@app.get("/ping")
async def ping() -> PingStatus:
    return PingStatus()
