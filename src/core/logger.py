import logging
import sys

import logfire

from src.config.settings import Settings, get_settings

_logfire_configured = False


def configure_logfire(settings: Settings | None = None) -> None:
    global _logfire_configured
    if _logfire_configured:
        return

    cfg = settings or get_settings()
    logfire.configure(
        service_name=cfg.logfire_service_name,
        service_version=cfg.app_version,
        environment=cfg.app_env,
        token=cfg.logfire_token or None,
        send_to_logfire="if-token-present",
    )
    _logfire_configured = True


def setup_logger(settings: Settings | None = None) -> logging.Logger:
    cfg = settings or get_settings()
    level = getattr(logging, cfg.log_level.upper(), logging.INFO)

    app_logger = logging.getLogger("briefready")
    app_logger.setLevel(level)
    app_logger.propagate = False

    if _logfire_configured:
        app_logger.handlers = [
            h for h in app_logger.handlers if isinstance(h, logfire.LogfireLoggingHandler)
        ]
        if not app_logger.handlers:
            logfire_handler = logfire.LogfireLoggingHandler()
            logfire_handler.setLevel(level)
            app_logger.addHandler(logfire_handler)
    elif not any(isinstance(h, logging.StreamHandler) for h in app_logger.handlers):
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setLevel(level)
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
        )
        stream_handler.setFormatter(formatter)
        app_logger.addHandler(stream_handler)

    return app_logger


logger = setup_logger()
