# FastAPI To-Do API

A small REST API for managing to-dos, built with FastAPI and SQLModel on SQLite.

## Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/` | Health check |
| POST | `/todos` | Create a to-do |
| GET | `/todos` | List all to-dos |
| GET | `/todos/{todo_id}` | Get one to-do |
| PATCH | `/todos/{todo_id}` | Update a to-do |
| DELETE | `/todos/{todo_id}` | Delete a to-do |

Interactive docs are available at `/docs` (Swagger UI) once the server is running.

## Tech stack

Python · FastAPI · SQLModel · SQLite · Uvicorn

## Getting started

```bash
pip install fastapi sqlmodel uvicorn
uvicorn main:app --reload
```

The SQLite database is created automatically on startup.
