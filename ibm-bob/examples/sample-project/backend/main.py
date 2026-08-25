"""
Sample FastAPI backend for IBM BOB example repository.
Demonstrates what a typical Python web service looks like.
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="Sample Backend API")


class User(BaseModel):
    id: int
    name: str
    email: str


USERS: list[User] = [
    User(id=1, name="Alice Johnson", email="alice@example.com"),
    User(id=2, name="Bob Smith", email="bob@example.com"),
]


@app.get("/")
def root():
    return {"status": "ok", "service": "sample-backend"}


@app.get("/users", response_model=list[User])
def list_users():
    """Return all users."""
    return USERS


@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):
    """Return a single user by ID."""
    user = next((u for u in USERS if u.id == user_id), None)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.post("/users", response_model=User, status_code=201)
def create_user(user: User):
    """Create a new user."""
    USERS.append(user)
    return user
