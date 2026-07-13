"""  
认证相关 API 路由  
"""  
from fastapi import APIRouter, Depends, HTTPException  
from fastapi.security import OAuth2PasswordBearer  
from sqlalchemy.ext.asyncio import AsyncSession  
from jose import JWTError  
from app.core.security import decode_access_token  
from app.database.session import get_db  
from app.entity.schemas import TokenResponse, UserLogin, UserRegister, UserResponse  
from app.services.user_service import user_service  
from app.core.logger import get_logger  
  
logger = get_logger(__name__)  
  
router = APIRouter(prefix="/api/auth", tags=["认证"])  
  
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")  
  
  
async def get_current_user(  
    token: str = Depends(oauth2_scheme),  
    db: AsyncSession = Depends(get_db),  
):  
    """从 JWT Token 中解析当前用户"""  
    credentials_exception = HTTPException(  
        status_code=401,  
        detail="无效的认证凭据",  
        headers={"WWW-Authenticate": "Bearer"},  
    )  
    try:  
        payload = decode_access_token(token)  
        user_id_str: str = payload.get("sub")  
        if user_id_str is None:  
            raise credentials_exception  
        user_id = int(user_id_str)  
    except (JWTError, ValueError):  
        raise credentials_exception  
  
    user = await user_service.get_user_by_id(db, user_id)  
    return user  
  
  
@router.post("/register", response_model=UserResponse, status_code=201)  
async def register(request: UserRegister, db: AsyncSession = Depends(get_db)):  
    """用户注册"""  
    user = await user_service.register(  
        db=db,  
        username=request.username,  
        email=request.email,  
        password=request.password,  
    )  
    return user  
  
  
@router.post("/login", response_model=TokenResponse)  
async def login(request: UserLogin, db: AsyncSession = Depends(get_db)):  
    """用户登录"""  
    logger.debug("调试信息：username = %s", request.username)  
    try:  
        user = await user_service.login(  
            db=db,  
            username=request.username,  
            password=request.password,  
        )  
        logger.info("用户 %s 登录成功", request.username)  
  
        access_token = await user_service.create_access_token_for_user(user)  
        return {  
            "access_token": access_token,  
            "token_type": "bearer",  
            "user": {  
                "id": user.id,  
                "username": user.username,  
                "email": user.email,  
                "avatar": user.avatar,  
                "roles": [],  
            },  
        }  
    except Exception as e:  
        logger.error("登录异常：%s", str(e), exc_info=True)  
        raise  
  
  
@router.get("/me", response_model=UserResponse)  
async def get_current_user_info(  
    current_user=Depends(get_current_user),  
    db: AsyncSession = Depends(get_db),  
):  
    """获取当前登录用户信息"""  
    roles = await user_service.get_user_roles(db, current_user)  
    return {  
        "id": current_user.id,  
        "username": current_user.username,  
        "email": current_user.email,  
        "phone": current_user.phone,  
        "avatar": current_user.avatar,  
        "is_active": current_user.is_active,  
        "is_superuser": current_user.is_superuser,  
        "roles": roles,  
        "last_login_at": current_user.last_login_at,  
        "created_at": current_user.created_at,  
    }  
