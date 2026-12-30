import time
from functools import lru_cache

import logfire
from langchain_groq import ChatGroq

from src.config.settings import get_settings

settings = get_settings()


@lru_cache
def get_llm(temperature: float = 1.0, *, bounded: bool = False) -> ChatGroq:
    if bounded:
        return ChatGroq(
            model=settings.groq_model,
            api_key=settings.groq_api_key,
            temperature=temperature,
            timeout=6,
            max_retries=0,
            max_tokens=3000,
        )
    start = time.perf_counter()
    inputs = {
        "model": settings.groq_model,
        "temperature": temperature,
        "api_key_configured": bool(settings.groq_api_key),
    }
    with logfire.span(
        "llm.get_llm",
        function="get_llm",
        stage="llm_init",
        inputs=inputs,
    ) as span:
        try:
            llm = ChatGroq(
                model=settings.groq_model,
                temperature=temperature,
                api_key=settings.groq_api_key,
            )
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            output = {"model": llm.model_name, "temperature": temperature}
            span.set_attribute("status", "ok")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.set_attribute("output", output)
            logfire.info(
                "get_llm completed",
                function="get_llm",
                stage="llm_init",
                status="ok",
                elapsed_ms=elapsed_ms,
                output=output,
            )
            return llm
        except Exception as exc:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            span.set_attribute("status", "error")
            span.set_attribute("elapsed_ms", elapsed_ms)
            span.record_exception(exc)
            logfire.error(
                "get_llm failed",
                function="get_llm",
                stage="llm_init",
                status="error",
                elapsed_ms=elapsed_ms,
                error_type=type(exc).__name__,
                error_message=str(exc),
                _exc_info=exc,
            )
            raise
