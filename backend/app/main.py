import logging

from fastapi import FastAPI

from backend.app.api.v1.health import router as health_router
from backend.app.core.config import settings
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

app.include_router(
    health_router,
    prefix=settings.api_v1_prefix,
    tags=["Health"],
)


@app.get("/")
async def root():
    logger.info("Root endpoint accessed")
    return {
        "message": "Welcome to NEXORA AI",
        "status": "running"
    }