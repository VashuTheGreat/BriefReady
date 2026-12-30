import re
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from secrets import compare_digest

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from api.routes import build_router
from api.security import HEADERS, Limits
from src.config.settings import Settings, get_settings
from src.core.startup import close_connections, init_connections


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    await init_connections(app)
    try:
        yield
    finally:
        await close_connections(app)


def create_app(settings: Settings) -> FastAPI:
    secret = settings.briefready_proxy_secret.get_secret_value()
    protected = settings.app_env not in {"development", "test"} or bool(secret)
    if settings.render and settings.app_env != "production":
        raise RuntimeError("Render requires APP_ENV=production")
    configured = re.fullmatch(r"[0-9a-f]{64}", secret) is not None
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=False,
        lifespan=lifespan,
        docs_url=None,
        redoc_url=None,
        redirect_slashes=False,
    )
    application.state.settings = settings
    application.state.limits = Limits(settings)
    origins = [
        o
        for o in settings.cors_origins
        if re.fullmatch(r"https?://[a-zA-Z0-9.-]+(:[0-9]+)?", o)
    ]
    if origins:
        application.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_credentials=False,
            allow_methods=["GET", "POST"],
            allow_headers=["Content-Type"],
        )

    @application.exception_handler(RequestValidationError)
    async def invalid(_request: Request, _exc: RequestValidationError):
        return JSONResponse({"detail": "Invalid request."}, 422)

    @application.middleware("http")
    async def protect(request: Request, call_next):
        try:
            health = request.method == "GET" and request.scope["path"] == "/health"
            if protected and not configured:
                response = JSONResponse({"detail": "Service unavailable."}, 503)
            elif protected and not health:
                values = request.headers.getlist("authorization")
                if len(values) != 1 or not compare_digest(
                    values[0].encode("latin-1"), f"Bearer {secret}".encode("ascii")
                ):
                    response = JSONResponse({"detail": "Unauthorized."}, 401)
                else:
                    response = await call_next(request)
            else:
                response = await call_next(request)
        except Exception:  # noqa: BLE001 - Do not propagate content-bearing exceptions to ASGI logs.
            response = JSONResponse({"detail": "Internal server error"}, 500)
        response.headers.update(HEADERS)
        return response

    application.include_router(build_router(settings))
    return application


app = create_app(get_settings())
