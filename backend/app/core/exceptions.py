
import logging

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


logger = logging.getLogger(__name__)


async def http_exception_handler(
    request: Request,
    exc: HTTPException
):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "message": exc.detail,
                "status_code": exc.status_code
            }
        },
        headers=exc.headers,
    )


async def general_exception_handler(
    request: Request,
    exc: Exception
):
    logger.exception(
        "Unexpected error occurred while processing %s",
        request.url.path
    )

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "message": "An unexpected server error occurred.",
                "status_code": 500
            }
        }
    )
