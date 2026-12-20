from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.workflow_routes import router as workflow_router


app = FastAPI(
    title="PyFlow Orchestrator",
    description="A Python-based Workflow Orchestration Platform",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to PyFlow Orchestrator!",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "Healthy"
    }


app.include_router(workflow_router)


dashboard_path = Path(__file__).resolve().parent.parent / "dashboard"

app.mount(
    "/dashboard",
    StaticFiles(directory=dashboard_path, html=True),
    name="dashboard"
)