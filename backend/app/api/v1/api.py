from fastapi import APIRouter
from app.api.v1.endpoints import runs, projects, metrics, auth

api_router = APIRouter()

api_router.include_router(runs.router, tags=["runs"])
api_router.include_router(projects.router, tags=["projects"])
api_router.include_router(metrics.router, tags=["metrics"])
api_router.include_router(auth.router, tags=["auth"])

