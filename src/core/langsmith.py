import os
import time

import logfire
from langsmith import Client

from src.config.settings import Settings, get_settings

_langsmith_configured = False
_langsmith_client: Client | None = None


def configure_langsmith(settings: Settings | None = None) -> bool:
    global _langsmith_client, _langsmith_configured
    if _langsmith_configured:
        return _langsmith_client is not None

    start = time.perf_counter()
    cfg = settings or get_settings()
    enabled = bool(cfg.langsmith_tracing and cfg.langsmith_api_key)
    inputs = {
        "tracing_requested": cfg.langsmith_tracing,
        "api_key_configured": bool(cfg.langsmith_api_key),
        "project": cfg.langsmith_project,
        "endpoint": cfg.langsmith_endpoint,
    }
    with logfire.span(
        "core.configure_langsmith",
        function="configure_langsmith",
        stage="startup",
        inputs=inputs,
    ) as span:
        try:
            if enabled:
                os.environ["LANGSMITH_TRACING"] = "true"
                os.environ["LANGSMITH_API_KEY"] = cfg.langsmith_api_key
                os.environ["LANGSMITH_PROJECT"] = cfg.langsmith_project
                os.environ["LANGSMITH_ENDPOINT"] = cfg.langsmith_endpoint
                _langsmith_client = Client(
                    api_url=cfg.langsmith_endpoint,
                    api_key=cfg.langsmith_api_key,
                )
            else:
                os.environ["LANGSMITH_TRACING"] = "false"
                _langsmith_client = None

            _langsmith_configured = True
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {
                "enabled": enabled,
                "project": cfg.langsmith_project,
                "endpoint": cfg.langsmith_endpoint,
            }
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "configure_langsmith completed",
                function="configure_langsmith",
                stage="startup",
                status="ok",
                elapsed_ms=elapsed_ms,
                output=output,
            )
            return enabled
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "configure_langsmith failed",
                function="configure_langsmith",
                stage="startup",
                status="error",
                elapsed_ms=elapsed_ms,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise


def get_langsmith_client() -> Client | None:
    return _langsmith_client
