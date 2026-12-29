import time
from typing import Annotated
from uuid import uuid4

import logfire
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from api.schemas.sessions import (
    SessionCreateRequest,
    SessionResponse,
    SessionUpdateRequest,
)
from api.schemas.tables.analysis_table import AnalysisTable
from src.services.database import get_db_session

router = APIRouter(prefix="/sessions", tags=["Sessions"])


@router.get(
    "/",
    response_model=list[SessionResponse],
    status_code=status.HTTP_200_OK,
    summary="List all analysis sessions",
)
async def get_all_sessions(
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> list[SessionResponse]:
    start = time.perf_counter()
    with logfire.span(
        "api.get_all_sessions",
        function="get_all_sessions",
        stage="api_route",
        inputs={},
    ) as span:
        try:
            stmt = select(AnalysisTable).order_by(AnalysisTable.updated_at.desc())
            result = await db.execute(stmt)
            rows = result.scalars().all()
            response = [SessionResponse.model_validate(row) for row in rows]
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {
                "count": len(response),
                "session_ids": [item.id for item in response],
            }
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "get_all_sessions completed",
                function="get_all_sessions",
                stage="api_route",
                status="ok",
                elapsed_ms=elapsed_ms,
                output=output,
            )
            return response
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "get_all_sessions failed",
                function="get_all_sessions",
                stage="api_route",
                status="error",
                elapsed_ms=elapsed_ms,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to fetch sessions",
            ) from exc


@router.get(
    "/{session_id}",
    response_model=SessionResponse,
    status_code=status.HTTP_200_OK,
    summary="Get session by ID",
)
async def get_session(
    session_id: str,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> SessionResponse:
    start = time.perf_counter()
    inputs = {"session_id": session_id}
    with logfire.span(
        "api.get_session",
        function="get_session",
        stage="api_route",
        inputs=inputs,
    ) as span:
        try:
            row = await db.get(AnalysisTable, session_id)
            if row is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Session not found",
                )

            response = SessionResponse.model_validate(row)
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {
                "session_id": response.id,
                "session_name": response.session_name,
            }
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "get_session completed",
                function="get_session",
                stage="api_route",
                status="ok",
                elapsed_ms=elapsed_ms,
                output=output,
            )
            return response
        except HTTPException:
            raise
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "get_session failed",
                function="get_session",
                stage="api_route",
                status="error",
                elapsed_ms=elapsed_ms,
                session_id=session_id,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to fetch session",
            ) from exc


@router.post(
    "/",
    response_model=SessionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new analysis session",
)
async def create_session(
    payload: SessionCreateRequest,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> SessionResponse:
    start = time.perf_counter()
    session_id = str(uuid4())
    inputs = {
        "session_id": session_id,
        "session_name": payload.session_name,
    }
    with logfire.span(
        "api.create_session",
        function="create_session",
        stage="api_route",
        inputs=inputs,
    ) as span:
        try:
            row = AnalysisTable(
                id=session_id,
                session_name=payload.session_name,
            )
            db.add(row)
            await db.commit()
            await db.refresh(row)

            response = SessionResponse.model_validate(row)
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {
                "session_id": response.id,
                "session_name": response.session_name,
            }
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "create_session completed",
                function="create_session",
                stage="api_route",
                status="ok",
                elapsed_ms=elapsed_ms,
                output=output,
            )
            return response
        except Exception as exc:
            await db.rollback()
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "create_session failed",
                function="create_session",
                stage="api_route",
                status="error",
                elapsed_ms=elapsed_ms,
                session_id=session_id,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create session",
            ) from exc


@router.patch(
    "/{session_id}",
    response_model=SessionResponse,
    status_code=status.HTTP_200_OK,
    summary="Update session values by ID",
)
async def update_session(
    session_id: str,
    payload: SessionUpdateRequest,
    db: Annotated[AsyncSession, Depends(get_db_session)],
) -> SessionResponse:
    start = time.perf_counter()
    updates = payload.model_dump(exclude_unset=True)
    inputs = {
        "session_id": session_id,
        "updated_fields": sorted(updates.keys()),
    }
    with logfire.span(
        "api.update_session",
        function="update_session",
        stage="api_route",
        inputs=inputs,
    ) as span:
        try:
            row = await db.get(AnalysisTable, session_id)
            if row is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Session not found",
                )

            if not updates:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="No fields provided for update",
                )

            for field, value in updates.items():
                setattr(row, field, value)

            await db.commit()
            await db.refresh(row)

            response = SessionResponse.model_validate(row)
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {
                "session_id": response.id,
                "updated_fields": sorted(updates.keys()),
            }
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "update_session completed",
                function="update_session",
                stage="api_route",
                status="ok",
                elapsed_ms=elapsed_ms,
                output=output,
            )
            return response
        except HTTPException:
            raise
        except Exception as exc:
            await db.rollback()
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "update_session failed",
                function="update_session",
                stage="api_route",
                status="error",
                elapsed_ms=elapsed_ms,
                session_id=session_id,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to update session",
            ) from exc
