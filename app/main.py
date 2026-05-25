from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
import uuid

app = FastAPI()
security = HTTPBearer()

USERS = {
    "albert": {"id": "user-albert", "password": "pass-albert", "role": "participant"},
    "byrone": {"id": "user-byrone", "password": "pass-byrone", "role": "participant"},
    "admin": {"id": "user-admin", "password": "pass-admin", "role": "admin"},
}

TOKENS = {}


class RegisterRequest(BaseModel):
    username: str
    password: str


def get_current_user(creds: HTTPAuthorizationCredentials = Depends(security)):
    uid = TOKENS.get(creds.credentials)
    if not uid:
        raise HTTPException(status_code=401, detail="Invalid token")

    for user in USERS.values():
        if user["id"] == uid:
            return user

    raise HTTPException(status_code=401, detail="Invalid token")


@app.post("/auth/register")
def register(payload: RegisterRequest):
    username = payload.username.strip()

    if not username:
        raise HTTPException(status_code=400, detail="Username is required")

    if username in USERS:
        raise HTTPException(status_code=409, detail="Username already exists")

    USERS[username] = {
        "id": f"user-{username}",
        "password": payload.password,
        "role": "participant",
    }

    return {
        "user_id": USERS[username]["id"],
        "username": username,
        "role": "participant",
    }


@app.post("/auth/login")
def login(username: str, password: str):
    user = USERS.get(username)

    if not user or user["password"] != password:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = str(uuid.uuid4())
    TOKENS[token] = user["id"]

    return {
        "token": token,
        "user_id": user["id"],
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/resource")
def resource(user=Depends(get_current_user)):
    return {
        "message": "ok",
        "user": user["id"],
        "role": user["role"],
    }


@app.get("/users/me")
def me(user=Depends(get_current_user)):
    return {
        "user_id": user["id"],
        "role": user["role"],
    }