"""  
数据库连接模块  
使用 SQLAlchemy 2.0 异步引擎  
"""  
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker  
from sqlalchemy.orm import declarative_base  
from app.config.settings import settings  
  
# 创建数据库引擎（使用 asyncpg 异步驱动）  
engine = create_async_engine(  
    settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://"),  
    pool_size=20,  
    max_overflow=10,  
    pool_timeout=30,  
    pool_pre_ping=True,  
    echo=settings.DEBUG  
)  
  
# 创建会话工厂  
async_session_maker = async_sessionmaker(  
    engine,  
    class_=AsyncSession,  
    expire_on_commit=False,  
    autocommit=False,  
    autoflush=False  
)  
  
# 创建 Base 类，用于定义 ORM 模型  
Base = declarative_base()  
  
# 依赖注入：获取数据库会话  
async def get_db() -> AsyncSession:  
    async with async_session_maker() as session:  
        try:  
            yield session  
            await session.commit()  
        except Exception:  
            await session.rollback()  
            raise  
        finally:  
            await session.close()  
SessionLocal = async_session_maker  