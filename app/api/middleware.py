import time
import uuid
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)

class ObservabilityTracingMiddleware(BaseHTTPMiddleware):
    """
    Middleware that attaches unique trace IDs to incoming requests,
    logs request metrics, and tracks processing latency.
    """
    async def dispatch(self, request: Request, call_next):
        trace_id = str(uuid.uuid4())
        request.state.trace_id = trace_id
        start_time = time.time()

        response = await call_next(request)
        
        process_time_ms = round((time.time() - start_time) * 1000, 2)
        response.headers["X-Trace-ID"] = trace_id
        response.headers["X-Process-Time-MS"] = str(process_time_ms)
        
        logger.info(f"Trace [{trace_id}] {request.method} {request.url.path} - Status: {response.status_code} - Duration: {process_time_ms}ms")
        return response
