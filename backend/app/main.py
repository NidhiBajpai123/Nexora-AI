import logging

from fastapi import FastAPI, HTTPException

from backend.app.api.v1.health import router as health_router
from backend.app.core.config import settings
from backend.app.core.exceptions import (
    general_exception_handler,
    http_exception_handler,
)
from backend.app.core.logging import setup_logging
from backend.app.api.v1.analysis import router as analysis_router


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
    http_exception_handler
)

app.add_exception_handler(
    Exception,
    general_exception_handler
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

@app.get("/")
async def root():
    logger.info("Root endpoint accessed")
    return {
        "message": "Welcome to NEXORA AI",
        "status": "running"
    }