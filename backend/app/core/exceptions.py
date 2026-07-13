"""全局异常处理模块
职责:
-捕获所有未处理的异常,返回统一JSON格式
区分已知异常(HTTP业务错误)和未知异常(程序Bug)
未知异常自动记录ERROR级别日志
注册方式(在main.py中):
from app.core.exceptions import register_exception_handlers
register_exception_handlers(app)
"""
from fastapi import FastAPI, Request, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from jose import JWTError
from app.core.logger import get_logger

logger = get_logger(__name__)

def register_exception_handlers(app: FastAPI):
    """注册全局异常处理器"""
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        """处理 HTTP 业务异常(如 400、401、404 等)"""
        # 4xx 客户端警告，5xx服务错误
        if 400 <= exc.status_code < 500:
            logger.warning(
                "HTTP %d: %s | path=%s", exc.status_code, exc.detail, request.url.path
            )
        else:
            logger.error(
                "HTTP %d: %s | path=%s", exc.status_code, exc.detail, request.url.path
            )
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "code": exc.status_code,
                "message": exc.detail,
                "data": None,
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        """处理 Pydantic 参数验证异常"""
        errors = []
        for error in exc.errors():
            field = ".".join(str(loc) for loc in error["loc"] if loc != "body")
            errors.append(f"{field}: {error['msg']}")
        logger.warning(
            "参数验证失败 | path=%s | errors=%s",
            request.url.path, errors,
        )
        return JSONResponse(
            status_code=422,
            content={
                "code": 422,
                "message": "参数验证失败",
                "data": errors,
            },
        )

    @app.exception_handler(JWTError)
    async def jwt_exception_handler(request: Request, exc: JWTError):
        """处理 JWT Token 解析异常"""
        logger.warning("JWT 验证失败 | path=%s | error=%s", request.url.path, str(exc))
        return JSONResponse(
            status_code=401,
            content={
                "code": 401,
                "message": "无效的认证凭据",
                "data": None,
            },
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception):
        """兜底：所有未捕获通用异常"""
        logger.error(
            "未处理的异常 | path=%s | method=%s | error=%s",
            request.url.path, request.method, str(exc),
            exc_info=True,  # 打印完整堆栈
        )
        return JSONResponse(
            status_code=500,
            content={
                "code": 500,
                "message": "服务器内部错误",
                "data": None,
            },
        )