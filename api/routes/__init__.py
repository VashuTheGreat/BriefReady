from fastapi import APIRouter

from api.routes.analysis import router as analysis_router
from api.routes.analysis_v2 import router as v2_router
from api.routes.auth_routes import router as auth_router
from api.routes.categories import router as categories_router
from api.routes.health import router as health_router
from src.config.settings import get_settings

settings = get_settings()

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(v2_router, prefix="/api/v2")
api_router.include_router(analysis_router, prefix=settings.api_prefix)
api_router.include_router(auth_router, prefix=settings.api_prefix)
api_router.include_router(categories_router, prefix=settings.api_prefix)

__all__ = ["api_router"]
