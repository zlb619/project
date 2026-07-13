"""API 请求日志记录中间件
职责:
- 记录每个 API 请求的方法、路径、客户端 IP
- 记录请求耗时(毫秒)
- 按状态码区分日志级别(2xx INFO /4xx WARNING /5xx ERROR)
- 跳过文档、健康检查高频接口减少日志垃圾
注册方式在main.py:CORS之后添加
"""
import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from app.core.logger import get_logger

# 独立请求日志logger，区分业务日志
logger = get_logger("request")
# 不需要打印日志的路由
SKIP_PATHS = [
    "/docs",
    "/redoc",
    "/openapi.json",
    "/favicon.ico",
    "/api/health"
]

class RequestLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        path = request.url.path
        # 跳过指定路径不打日志
        if any(path.startswith(skip) for skip in SKIP_PATHS):
            return await call_next(request)

        method = request.method
        client_ip = request.client.host if request.client else "unknown"
        content_length = request.headers.get("content-length", "0")
        # 请求进入日志
        logger.info("-> %s %s | ip=%s | size=%s", method, path, client_ip, content_length)

        start_time = time.time()
        response = await call_next(request)
        duration_ms = (time.time() - start_time) * 1000
        status_code = response.status_code

        # 根据状态码分级打印响应日志
        if status_code >= 500:
            logger.error("<- %s %s | status=%d | %.1fms", method, path, status_code, duration_ms)
        elif status_code >= 400:
            logger.warning("<- %s %s | status=%d | %.1fms", method, path, status_code,duration_ms)
        else:
            logger.info("<- %s %s | status=%d | %.1fms", method, path, status_code, duration_ms)

        return response