
import logging

from fastapi import FastAPI, HTTPException

from backend.app.api.v1.health import router as health_router
from backend.app.api.v1.analysis import router as analysis_router
from backend.app.api.v1.auth import router as auth_router
from backend.app.api.v1.projects import router as projects_router
from backend.app.api.v1.datasets import router as datasets_router

from backend.app.core.config import settings
from backend.app.core.exceptions import (
    general_exception_handler,
    http_exception_handler,
)
from backend.app.core.logging import setup_logging


setup_logging()

logger = logging.getLogger(__name__)
logger.info("NEXORA AI API is starting...")


app = FastAPI(
    title=settings.app_name,
    description="Intelligence Beyond Data.",
    version=settings.app_version,
    debug=settings.debug,
)

app.add_exception_handler(
    HTTPException,
    http_exception_handler,
)

app.add_exception_handler(
    Exception,
    general_exception_handler,
)


app.include_router(
    health_router,
    prefix=settings.api_v1_prefix,
    tags=["Health"],
)

app.include_router(
    analysis_router,
    prefix=settings.api_v1_prefix,
    tags=["Analysis"],
)

app.include_router(
    auth_router,
    prefix=settings.api_v1_prefix,
    tags=["Authentication"],
)

app.include_router(
    projects_router,
    prefix=settings.api_v1_prefix,
    tags=["Projects"],
)
app.include_router(
    datasets_router,
    prefix=settings.api_v1_prefix,
    tags=["Datasets"],
)

@app.get("/")
async def root():
    logger.info("Root endpoint accessed")
    return {
        "message": "Welcome to NEXORA AI",
        "status": "running",
    }