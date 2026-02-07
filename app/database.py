from typing import Annotated

from fastapi import Depends
from sqlmodel import Session as SQLSession
from sqlmodel import SQLModel, create_engine

from app.utils import json_serializer, settings

engine = create_engine(str(settings.psql_url), json_serializer=json_serializer)


def setup_tables():
    SQLModel.metadata.create_all(engine)


def get_session():
    with SQLSession(engine, expire_on_commit=False) as session:
        yield session


Session = Annotated[SQLSession, Depends(get_session)]
