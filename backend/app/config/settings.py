"""  
全局配置模块  
使用 pydantic-settings 管理所有配置项，支持从 .env 文件和环境变量读取  
加载优先级：环境变量（系统级别） > .env 文件 > 代码中的默认值  
"""  
from pydantic_settings import BaseSettings  
  
class Settings(BaseSettings):  
    """应用全局配置"""  
      
    # ── 应用基础配置 ──────────────────────────────────  
    APP_NAME: str = "RSOD Agent Platform"  
    APP_VERSION: str = "0.1.0"  
    DEBUG: bool = True  
    LOG_LEVEL: str = "INFO"  
      
    # ── 数据库配置 ────────────────────────────────────  
    DB_HOST: str = "localhost"  
    DB_PORT: int = 5432  
    DB_NAME: str = "rsod_db"  
    DB_USER: str = "root"  
    DB_PASSWORD: str = "123456"  
      
    @property  
    def DATABASE_URL(self) -> str:  
        return f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"  
      
    # ── Redis 配置 ────────────────────────────────────  
    REDIS_HOST: str = "localhost"  
    REDIS_PORT: int = 6379  
    REDIS_DB: int = 0  
      
    @property  
    def REDIS_URL(self) -> str:  
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"  
      
    # ── MinIO 配置 ────────────────────────────────────  
    MINIO_ENDPOINT: str = "localhost:9000"  
    MINIO_ACCESS_KEY: str = "minioadmin"  
    MINIO_SECRET_KEY: str = "minioadmin"  
    MINIO_SECURE: bool = False  
    MINIO_BUCKET_NAME: str = "rsod-assets"  
      
    # ── Ollama 配置 ───────────────────────────────────  
    OLLAMA_BASE_URL: str = "http://localhost:11434 "  
      
    # ── JWT 配置 ← 添加这些！──────────────────────────  
    SECRET_KEY: str = "your-secret-key-change-in-production"  
    ALGORITHM: str = "HS256"  
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30  
      
    # ── API 配置 ──────────────────────────────────────  
    API_HOST: str = "0.0.0.0"  
    API_PORT: int = 8000  
      
    class Config:  
        env_file = ".env"  
        env_file_encoding = "utf-8"  
        case_sensitive = True  
  
  
# 创建全局配置实例  
settings = Settings()  
# ── ⽇志配置 ──────────────────────────────────────
LOG_LEVEL: str = "INFO" # 已有，⽇志级别
LOG_DIR: str = "logs" # ⽇志⽬录（相对于 backend/）
LOG_MAX_BYTES: int = 10 * 1024 * 1024 # 单⽂件最⼤ 10MB
LOG_BACKUP_COUNT: int = 5 # 保留 5 份历史⽇志