"""Per-worker, event-loop-local admission control. No message or header storage."""

from collections import Counter, OrderedDict
from math import ceil
from time import monotonic

from fastapi import Request
from fastapi.responses import JSONResponse

from src.config.settings import Settings

MAX_BODY = 256 * 1024
HEADERS = {
    "Cache-Control": "no-store",
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'; base-uri 'none'",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


def peer(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def limited(seconds: int) -> JSONResponse:
    return JSONResponse(
        {"detail": "Busy. Please retry later."},
        429,
        headers={"Retry-After": str(seconds)},
    )


class Limits:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.windows: OrderedDict[str, tuple[float, int]] = OrderedDict()
        self.active: Counter[str] = Counter()

    def retry_after(self, client: str) -> int:
        now = monotonic()
        while self.windows and next(iter(self.windows.values()))[0] <= now:
            self.windows.popitem(last=False)
        if (
            client not in self.windows
            and len(self.windows) >= self.settings.rate_limit_clients
        ):
            return ceil(next(iter(self.windows.values()))[0] - now)
        until, count = self.windows.get(client, (now + 60, 0))
        if count >= self.settings.requests_per_minute:
            return ceil(until - now)
        self.windows[client] = (until, count + 1)
        return 0

    def acquire(self, client: str) -> bool:
        if (
            self.active.total() >= self.settings.ai_max_concurrent
            or self.active[client] >= self.settings.ai_per_client
        ):
            return False
        self.active[client] += 1
        return True

    def release(self, client: str) -> None:
        self.active[client] -= 1
        if not self.active[client]:
            del self.active[client]
