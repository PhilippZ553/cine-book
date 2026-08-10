from fastapi import FastAPI
from pydantic import BaseModel

# Dummy-DB
movies_db = []

app = FastAPI(title="CineBook API")


class Movie(BaseModel):
    id: int
    title: str
    duration_minutes: int


@app.get("/")
async def online_check():
    return {"status": "CineBook API läuft!"}


@app.get("/movies")
async def movie_list():
    return movies_db


@app.post("/movies")
async def add_movie(movie: Movie):
    movies_db.append(movie)
    return movie
