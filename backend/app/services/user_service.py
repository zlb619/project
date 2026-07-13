from typing import List, Optional  
from fastapi import HTTPException  
from sqlalchemy.ext.asyncio import AsyncSession  
from sqlalchemy import select  
from app.core.security import create_access_token, hash_password, verify_password  
from app.entity.db_models import User  
  
  
class UserService:  
    """用户服务"""  
  
    @staticmethod  
    async def register(db: AsyncSession, username: str, email: str, password: str) -> User:  
        """用户注册"""  
        result = await db.execute(select(User).filter(User.username == username))  
        existing_user = result.scalars().first()  
        if existing_user:  
            raise HTTPException(status_code=400, detail="用户名已存在")  
  
        result = await db.execute(select(User).filter(User.email == email))  
        existing_email = result.scalars().first()  
        if existing_email:  
            raise HTTPException(status_code=400, detail="邮箱已被注册")  
  
        new_user = User(  
            username=username,  
            email=email,  
            hashed_password=hash_password(password),  
        )  
        db.add(new_user)  
        await db.commit()  
        await db.refresh(new_user)  
        return new_user  
  
    @staticmethod  
    async def login(db: AsyncSession, username: str, password: str) -> User:  
        """用户登录"""  
        result = await db.execute(select(User).filter(User.username == username))  
        user = result.scalars().first()  
        if not user:  
            raise HTTPException(status_code=401, detail="用户名或密码错误")  
  
        if not verify_password(password, user.hashed_password):  
            raise HTTPException(status_code=401, detail="用户名或密码错误")  
  
        return user  
  
    @staticmethod  
    async def create_access_token_for_user(user: User) -> str:  
        """为用户生成 JWT Token"""  
        return create_access_token(data={"sub": str(user.id)})  
  
    @staticmethod  
    async def get_user_roles(db: AsyncSession, user: User) -> List[str]:  
        """获取用户的角色标识列表"""  
        return []  
  
    @staticmethod  
    async def get_user_by_id(db: AsyncSession, user_id: int) -> User:  
        """根据 ID 获取用户"""  
        result = await db.execute(select(User).filter(User.id == user_id))  
        user = result.scalars().first()  
        if not user:  
            raise HTTPException(status_code=404, detail="用户不存在")  
        return user  
  
    @staticmethod  
    async def get_user_by_username(db: AsyncSession, username: str) -> Optional[User]:  
        """根据用户名获取用户"""  
        result = await db.execute(select(User).filter(User.username == username))  
        return result.scalars().first()  
  
  
user_service = UserService()  
