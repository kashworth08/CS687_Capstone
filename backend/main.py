from fastapi import FastAPI, Depends
from backend.auth import verify_microsoft_token
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import User

app = FastAPI(
    title = "HR Management System API",
    description = "Backend API for managing HR consulting clients and employees.",
    version = "1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins = [
        "https://redesigned-telegram-v6grgpw5vp9x2xxwq-5173.app.github.dev"
    ],
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"]
)

@app.get("/")
def root():
    return {
        "message": "HR Management System API is running",
        "status": "success"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }

@app.get("/protected")
def protected_route(
    microsoft_user = Depends(verify_microsoft_token),
    db: Session = Depends(get_db)
    ):
    microsoft_id = microsoft_user.get("oid")
    email = microsoft_user.get("preferred_username")

    user = db.query(User).filter(
        User.microsoft_id == microsoft_id
    ).first()
    if not user:
        return {
            "message": "Microsoft authentication successful, but no HR account exists yet.",
            "name": microsoft_user.get("name"),
            "email": email,
            "user_id": microsoft_id
        }

    return {
        "message": "Microsoft authentication and database lookup successful!",
        "name": f"{user.first_name} {user.last_name}",
        "email": user.email,
        "role": user.role,
        "user_id": user.id
    }