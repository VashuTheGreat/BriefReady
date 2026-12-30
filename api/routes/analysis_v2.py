from fastapi import APIRouter, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from logfire import suppress_instrumentation

from api.schemas.analysis import CanonicalAnalysisRequest
from api.schemas.canonical import CanonicalAnalysisResponse
from src.services.analysis.engine import analyze


class PrivateAnalysisRoute(APIRoute):
    def get_route_handler(self):
        handler = super().get_route_handler()

        async def private(request: Request):
            with suppress_instrumentation():
                try:
                    return await handler(request)
                except RequestValidationError as exc:
                    # Default FastAPI errors include input values, even for invalid consent.
                    fields = CanonicalAnalysisRequest.model_fields
                    return JSONResponse(
                        status_code=422,
                        content={
                            "detail": [
                                {
                                    "loc": ["body", e["loc"][-1]]
                                    if e["loc"] and e["loc"][-1] in fields
                                    else ["body"],
                                    "msg": e["msg"]
                                    if e["type"] != "json_invalid"
                                    else "Invalid JSON",
                                    "type": e["type"],
                                }
                                for e in exc.errors()[:10]
                            ]
                        },
                    )
                except Exception:  # noqa: BLE001 - Prevent framework error reports from exposing client text.
                    return JSONResponse(
                        status_code=500,
                        content={"detail": "Analysis failed. Please retry."},
                    )

        return private


router = APIRouter(tags=["Analysis"], route_class=PrivateAnalysisRoute)


@router.post(
    "/analyze",
    response_model=CanonicalAnalysisResponse,
    summary="Analyze a request without storage",
)
async def analyze_request(
    payload: CanonicalAnalysisRequest,
) -> CanonicalAnalysisResponse:
    return await analyze(payload)
