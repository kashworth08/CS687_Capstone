from fastapi import FastAPI 

app = FastAPI(
    title = "HR Management System API",
    description = "Backend API for managing HR consulting clients and employees.",
    version = "1.0.0"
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