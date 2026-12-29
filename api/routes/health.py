from fastapi import APIRouter, status
from pydantic import BaseModel

from src.config.settings import get_settings
from src.core.logger import logger

router = APIRouter(tags=["Health"])


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    environment: str


@router.get(
    "/health",
    response_model=HealthResponse,
    status_code=status.HTTP_200_OK,
    summary="Health check",
)
async def health_check() -> HealthResponse:
    """Return service liveness metadata for monitoring and uptime checks."""
    settings = get_settings()
    logger.info("Health check requested")
    return HealthResponse(
        status="ok",
        app_name=settings.app_name,
        version=settings.app_version,
        environment=settings.app_env,
    )
