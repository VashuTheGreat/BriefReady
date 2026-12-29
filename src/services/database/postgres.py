import importlib
import time
from collections.abc import AsyncIterator
from typing import Any

import logfire
from fastapi import HTTPException, status
from psycopg import Error as PsycopgError
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from src.config.settings import Settings, get_settings


class Base(DeclarativeBase):
    pass


_db_engine: AsyncEngine | None = None
_session_factory: async_sessionmaker[AsyncSession] | None = None


def _normalize_database_url(url: str) -> str:
    if url.startswith("postgresql+"):
        return url
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+psycopg://", 1)
    if url.startswith("postgres://"):
        return url.replace("postgres://", "postgresql+psycopg://", 1)
    return url


async def init_database(settings: Settings | None = None) -> AsyncEngine | None:
    global _db_engine, _session_factory
    if _db_engine is not None:
        return _db_engine

    start = time.perf_counter()
    cfg = settings or get_settings()
    inputs = {
        "database_url_configured": bool(cfg.database_url),
        "pool_min_size": cfg.db_pool_min_size,
        "pool_max_size": cfg.db_pool_max_size,
        "connect_timeout": cfg.db_connect_timeout,
        "sslmode": cfg.db_sslmode,
    }
    with logfire.span(
        "database.init_database",
        function="init_database",
        stage="startup",
        inputs=inputs,
    ) as span:
        if not cfg.database_url:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {"connected": False, "reason": "database_url_missing"}
            span.set_attribute("status", "skipped")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "init_database skipped",
                function="init_database",
                stage="startup",
                status="skipped",
                elapsed_ms=elapsed_ms,
                output=output,
            )
            return None

        connect_args: dict[str, Any] = {"connect_timeout": int(cfg.db_connect_timeout)}
        if "sslmode=" not in cfg.database_url:
            connect_args["sslmode"] = cfg.db_sslmode

        engine = create_async_engine(
            _normalize_database_url(cfg.database_url),
            pool_size=cfg.db_pool_max_size,
            max_overflow=max(cfg.db_pool_max_size, 1),
            pool_pre_ping=True,
            connect_args=connect_args,
        )
        try:
            importlib.import_module("api.schemas.tables.analysis_table")

            async with engine.begin() as conn:
                await conn.execute(text("SELECT 1"))
                await conn.run_sync(Base.metadata.create_all)

            _db_engine = engine
            _session_factory = async_sessionmaker(
                bind=engine,
                class_=AsyncSession,
                expire_on_commit=False,
            )
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {
                "connected": True,
                "tables": sorted(Base.metadata.tables.keys()),
            }
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "init_database completed",
                function="init_database",
                stage="startup",
                status="ok",
                elapsed_ms=elapsed_ms,
                output=output,
            )
            return _db_engine
        except Exception as exc:
            await engine.dispose()
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "init_database failed",
                function="init_database",
                stage="startup",
                status="error",
                elapsed_ms=elapsed_ms,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise


async def close_database() -> None:
    global _db_engine, _session_factory
    if _db_engine is None:
        return

    start = time.perf_counter()
    with logfire.span(
        "database.close_database",
        function="close_database",
        stage="shutdown",
        inputs={},
    ) as span:
        try:
            await _db_engine.dispose()
            _db_engine = None
            _session_factory = None
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {"closed": True}
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "close_database completed",
                function="close_database",
                stage="shutdown",
                status="ok",
                elapsed_ms=elapsed_ms,
                output=output,
            )
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "close_database failed",
                function="close_database",
                stage="shutdown",
                status="error",
                elapsed_ms=elapsed_ms,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise


def get_db_engine() -> AsyncEngine | None:
    return _db_engine


def get_session_factory() -> async_sessionmaker[AsyncSession] | None:
    return _session_factory


async def get_db_session() -> AsyncIterator[AsyncSession]:
    if _session_factory is None:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database is not initialized",
        )

    async with _session_factory() as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise


async def check_database_health() -> bool:
    start = time.perf_counter()
    with logfire.span(
        "database.check_database_health",
        function="check_database_health",
        stage="health_check",
        inputs={"engine_initialized": _db_engine is not None},
    ) as span:
        if _db_engine is None:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {"healthy": False, "reason": "engine_not_initialized"}
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            return False

        try:
            async with _db_engine.connect() as conn:
                await conn.execute(text("SELECT 1"))
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {"healthy": True}
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            return True
        except (SQLAlchemyError, PsycopgError, OSError, RuntimeError) as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "check_database_health failed",
                function="check_database_health",
                stage="health_check",
                status="error",
                elapsed_ms=elapsed_ms,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            return False
