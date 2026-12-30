import logfire
from fastapi import FastAPI
from psycopg import Error as PsycopgError
from sqlalchemy.exc import SQLAlchemyError

from src.config.settings import get_settings
from src.core.langsmith import configure_langsmith
from src.core.logger import configure_logfire, logger, setup_logger
from src.services.database import close_database, init_database


async def init_connections(app: FastAPI) -> None:
    settings = get_settings()
    app.state.settings = settings

    configure_logfire(settings)
    setup_logger(settings)
    langsmith_enabled = configure_langsmith(settings)
    app.state.langsmith_enabled = langsmith_enabled
    try:
        db_engine = await init_database(settings)
    except (SQLAlchemyError, PsycopgError, OSError, RuntimeError, ValueError):
        # Legacy routes already return 503 when no session factory is available.
        logger.warning(
            "Legacy database unavailable. Stateless analysis remains enabled."
        )
        db_engine = None
    app.state.db_engine = db_engine
    logfire.instrument_fastapi(app, excluded_urls="/health,/api/v2/analyze")

    logger.info(
        "Startup initialized | app=%s env=%s collection=%s groq_configured=%s logfire_configured=%s langsmith_configured=%s db_configured=%s",
        settings.app_name,
        settings.app_env,
        settings.collection_name,
        bool(settings.groq_api_key),
        bool(settings.logfire_token),
        langsmith_enabled,
        db_engine is not None,
    )


async def close_connections(app: FastAPI) -> None:
    settings = getattr(app.state, "settings", None) or get_settings()
    await close_database()
    logger.info(
        "Shutdown completed | app=%s env=%s", settings.app_name, settings.app_env
    )
