from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlmodel import SQLModel, Field, select
from sqlmodel.ext.asyncio.session import AsyncSession
import bcrypt

from database import init_db, get_session, reset_db

# refactor this class


class UserPublic(SQLModel):
    id: int
    username: str

# not a table!


class UserRegister(SQLModel):
    username: str
    password: str


class User(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True)
    password_hash: str


class Movie(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    duration_minutes: int


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(title="CineBook API", lifespan=lifespan)


def get_password_hash(password: str) -> str:
    password_encode = password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_encode, salt)
    return hashed.decode('utf-8')


@app.get("/")
async def online_check():
    return {"status": "CineBook API läuft!"}


@app.get("/movies")
async def list_movies(session: AsyncSession = Depends(get_session)):
    result = await session.exec(select(Movie))
    movies = result.all()
    return movies

# refactor this function


@app.post("/register", response_model=UserPublic)
async def register_user(regUser: UserRegister, session: AsyncSession = Depends(get_session)):
    user = User()
    user.password_hash = get_password_hash(regUser.password)
    user.username = regUser.username

    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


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
