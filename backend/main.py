
from fastapi import FastAPI

from backend.api.datasets import router as datasets_router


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


# Register dataset APIs
app.include_router(datasets_router)
