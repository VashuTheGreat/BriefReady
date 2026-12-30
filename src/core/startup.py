from fastapi import FastAPI
from psycopg import Error as PsycopgError
from sqlalchemy.exc import SQLAlchemyError

from src.core.logger import logger
from src.services.database import close_database, init_database


async def init_connections(app: FastAPI) -> None:
    settings = app.state.settings
    app.state.langsmith_enabled = False
    app.state.db_engine = None
    if not settings.legacy_enabled:
        return
    try:
        app.state.db_engine = await init_database(settings)
    except SQLAlchemyError, PsycopgError, OSError, RuntimeError, ValueError:
        logger.warning(
            "Legacy database unavailable. Stateless analysis remains enabled."
        )


async def close_connections(app: FastAPI) -> None:
    if app.state.db_engine is not None:
        await close_database()
