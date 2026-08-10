from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlmodel import SQLModel, Field, select
from sqlmodel.ext.asyncio.session import AsyncSession

from database import init_db, get_session, reset_db


class Movie(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    duration_minutes: int


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(title="CineBook API", lifespan=lifespan)


@app.get("/")
async def online_check():
    return {"status": "CineBook API läuft!"}


@app.get("/movies")
async def list_movies(session: AsyncSession = Depends(get_session)):
    result = await session.exec(select(Movie))
    movies = result.all()
    return movies


@app.post("/movies")
async def add_movie(movie: Movie, session: AsyncSession = Depends(get_session)):
    session.add(movie)
    await session.commit()
    await session.refresh(movie)
    return movie


@app.delete("/reset")
async def drop_db():
    await reset_db()
    return {"message": "Datenbank wurde erfolgreich zurückgesetzt!"}
