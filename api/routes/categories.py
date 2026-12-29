import time
from typing import get_args

import logfire
from fastapi import APIRouter, HTTPException, status

from api.schemas.categories import CategoryResponse
from src.agents.models.structure.analyser import ProjectCategory

router = APIRouter(prefix="/categories", tags=["Categories"])


@router.get(
    "/",
    response_model=CategoryResponse,
    status_code=status.HTTP_200_OK,
    summary="List supported project categories",
)
async def get_categories() -> CategoryResponse:
    start = time.perf_counter()
    with logfire.span(
        "api.get_categories",
        function="get_categories",
        stage="api_route",
        inputs={},
    ) as span:
        try:
            categories = list(get_args(ProjectCategory))
            response = CategoryResponse(category=categories)
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {
                "count": len(categories),
                "categories": categories,
            }
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "get_categories completed",
                function="get_categories",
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
                "get_categories failed",
                function="get_categories",
                stage="api_route",
                status="error",
                elapsed_ms=elapsed_ms,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to load categories",
            ) from exc
