from fastapi import APIRouter

from api.routes.analysis_v2 import router as v2_router
from api.routes.categories import router as categories_router
from api.routes.health import router as health_router
from src.config.settings import Settings


def build_router(settings: Settings) -> APIRouter:
    router = APIRouter()
    router.include_router(health_router)
    router.include_router(v2_router, prefix="/api/v2")
    router.include_router(categories_router, prefix="/api/v1")
    if settings.legacy_enabled:
        from api.routes.analysis import router as analysis_router
        from api.routes.auth_routes import router as sessions_router

        router.include_router(analysis_router, prefix="/api/v1")
        router.include_router(sessions_router, prefix="/api/v1")
    return router
