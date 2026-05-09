"""Auth Middleware - rate limiting and request logging"""
import time, structlog
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from collections import defaultdict

logger = structlog.get_logger()
_request_counts: dict = defaultdict(list)

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, max_requests=60, window_seconds=60):
        super().__init__(app)
        self.max_requests = max_requests
        self.window = window_seconds

    async def dispatch(self, request: Request, call_next):
        ip = request.client.host if request.client else "unknown"
        now = time.time()
        _request_counts[ip] = [t for t in _request_counts[ip] if t > now - self.window]
        if len(_request_counts[ip]) >= self.max_requests:
            return Response('{"detail":"Rate limit exceeded"}', status_code=429, media_type="application/json")
        _request_counts[ip].append(now)
        start = time.time()
        response = await call_next(request)
        logger.info("req", method=request.method, path=request.url.path, status=response.status_code, ms=round((time.time()-start)*1000,1), ip=ip)
        return response
