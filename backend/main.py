
from fastapi import FastAPI

app = FastAPI(
    title="ModelPilot AI",
    description="An Intelligent AutoML and MLOps Platform",
    version="1.0.0"
)

@app.get("/")
def home():
    return {
        "message": "Welcome to ModelPilot AI",
        "status": "running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "ModelPilot AI"
    }
