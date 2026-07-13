""" 健康检查 API 路由
接口列表:
- GET /api/health 基础健康检查(应⽤存活探测)
- GET /api/health/detail 详细健康检查(数据库/Redis/MinIO连通性)
设计原则:
- 基础检查不依赖外部服务，响应快，用于容器存活探针
- 详细检查逐个校验所有依赖，任一异常仅标记状态，不抛500
"""
from fastapi import APIRouter
from app.config.settings import settings
from app.core.logger import get_logger

# 模块日志初始化（统一规范）
logger = get_logger(__name__)

router = APIRouter(tags=["健康检查"])

@router.get("/api/health")
async def health_check():
    """基础健康探测（liveness probe）"""
    logger.info("执行基础存活健康检测")
    return {
        "code": 200,
        "message": "ok",
        "data": {
            "status": "healthy",
            "app_name": settings.APP_NAME,
            "version": settings.APP_VERSION,
        },
    }

@router.get("/api/health/detail")
async def health_check_detail():
    """完整依赖健康检查（readiness probe）"""
    logger.info("执行全依赖详细健康检测")
    services = {}

    # 1. 校验 PostgreSQL
    try:
        from sqlalchemy import text
        from app.database.session import SessionLocal
        db = SessionLocal()
        db.execute(text("SELECT 1"))
        db.close()
        services["database"] = {"status": "healthy", "message": "PostgreSQL 连接正常"}
    except Exception as e:
        err_msg = str(e)
        services["database"] = {"status": "unhealthy", "message": f"PostgreSQL 连接失败: {err_msg}"}
        logger.error("PostgreSQL 健康检测异常: %s", err_msg)

    # 2. 校验 Redis
    try:
        import redis
        r = redis.from_url(settings.REDIS_URL)
        r.ping()
        r.close()
        services["redis"] = {"status": "healthy", "message": "Redis 连接正常"}
    except Exception as e:
        err_msg = str(e)
        services["redis"] = {"status": "unhealthy", "message": f"Redis 连接失败: {err_msg}"}
        logger.error("Redis 健康检测异常: %s", err_msg)

    # 3. 校验 MinIO
    try:
        from app.storage.minio_client import MinIOClient
        minio = MinIOClient()
        minio.client.list_buckets()
        services["minio"] = {"status": "healthy", "message": "MinIO 连接正常"}
    except Exception as e:
        err_msg = str(e)
        services["minio"] = {"status": "unhealthy", "message": f"MinIO 连接失败: {err_msg}"}
        logger.error("MinIO 健康检测异常: %s", err_msg)

    # 汇总整体服务状态
    all_healthy = all(item["status"] == "healthy" for item in services.values())
    overall_status = "healthy" if all_healthy else "degraded"

    return {
        "code": 200,
        "message": "ok",
        "data": {
            "status": overall_status,
            "app_name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "services": services,
        },
    }