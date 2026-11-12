from fastapi import FastAPI, Depends
from auth import verify_microsoft_token
from fastapi.middleware.cors import CORSMiddleware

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
def protected_route(user = Depends(verify_microsoft_token)):
    return {
        "message": "Microsoft authentication successful!",
        "name": user.get("name"),
        "email": user.get("preferred_username"),
        "user_id": user.get("oid")
    }