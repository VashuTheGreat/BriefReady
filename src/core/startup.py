import logfire
from fastapi import FastAPI

from src.config.settings import get_settings
from src.core.logger import configure_logfire, logger, setup_logger


async def init_connections(app: FastAPI) -> None:
    settings = get_settings()
    app.state.settings = settings

    configure_logfire(settings)
    setup_logger(settings)
    logfire.instrument_fastapi(app, excluded_urls="/health")

    logger.info(
        "Startup initialized | app=%s env=%s collection=%s groq_configured=%s logfire_configured=%s",
        settings.app_name,
        settings.app_env,
        settings.collection_name,
        bool(settings.groq_api_key),
        bool(settings.logfire_token),
    )


async def close_connections(app: FastAPI) -> None:
    settings = getattr(app.state, "settings", None) or get_settings()
    logger.info("Shutdown completed | app=%s env=%s", settings.app_name, settings.app_env)
