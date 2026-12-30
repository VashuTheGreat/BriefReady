import asyncio
import json
import re

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from fastapi.routing import APIRoute
from logfire import suppress_instrumentation

from api.schemas.analysis import CanonicalAnalysisRequest
from api.schemas.canonical import CanonicalAnalysisResponse
from api.security import MAX_BODY, limited, peer
from src.services.analysis.engine import analyze


def unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Ambiguous JSON fields")
    return fields


class PrivateAnalysisRoute(APIRoute):
    def get_route_handler(self):
        handler = super().get_route_handler()

        async def private(request: Request):
            delay = request.app.state.limits.retry_after(peer(request))
            if delay:
                return limited(delay)
            headers = request.headers
            if (
                len(headers.getlist("content-type")) != 1
                or "content-encoding" in headers
                or not re.fullmatch(
                    r'application/json(?:\s*;\s*charset=(?:utf-8|"utf-8"))?',
                    headers["content-type"],
                    re.IGNORECASE,
                )
            ):
                return JSONResponse({"detail": "Expected UTF-8 JSON."}, 415)
            size = headers.get("content-length")
            if size and (
                len(size) > 10
                or not size.isascii()
                or not size.isdigit()
                or int(size) > MAX_BODY
            ):
                return JSONResponse({"detail": "Request too large."}, 413)

            body = bytearray()
            try:
                async with asyncio.timeout(10):
                    async for chunk in request.stream():
                        if len(body) + len(chunk) > MAX_BODY:
                            return JSONResponse({"detail": "Request too large."}, 413)
                        body.extend(chunk)
                # Reject conflicting consent values before FastAPI collapses duplicate keys.
                json.loads(body.decode("utf-8"), object_pairs_hook=unique_fields)
            except TimeoutError:
                return JSONResponse({"detail": "Request timed out."}, 408)
            except UnicodeDecodeError:
                return JSONResponse({"detail": "Invalid encoding."}, 400)
            except ValueError, RecursionError:
                return JSONResponse({"detail": "Invalid JSON."}, 422)

            async def receive():
                return {"type": "http.request", "body": bytes(body), "more_body": False}

            with suppress_instrumentation():
                return await handler(Request(request.scope, receive))

        return private


router = APIRouter(tags=["Analysis"], route_class=PrivateAnalysisRoute)


@router.post(
    "/analyze",
    response_model=CanonicalAnalysisResponse,
    summary="Analyze a request without storage",
)
async def analyze_request(request: Request, payload: CanonicalAnalysisRequest):
    if not payload.ai_consent:
        return await analyze(payload)
    limits = request.app.state.limits
    client = peer(request)
    if not limits.acquire(client):
        return limited(2)
    try:
        return await analyze(payload)
    finally:
        limits.release(client)
