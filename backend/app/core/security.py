"""  
安全工具模块  
- 密码哈希与校验（bcrypt）  
- JWT Token 生成与验证  
"""  
from datetime import datetime, timedelta  
from jose import jwt  
import bcrypt  
from app.config.settings import settings  
  
  
def hash_password(password: str) -> str:  
    """将明文密码加密为哈希值"""  
    max_length = 72  
    password_bytes = password.encode("utf-8")  
    if len(password_bytes) > max_length:  
        password_bytes = password_bytes[:max_length]  
    salt = bcrypt.gensalt()  
    return bcrypt.hashpw(password_bytes, salt).decode("utf-8")  
  
  
def verify_password(plain_password: str, hashed_password: str) -> bool:  
    """校验明文密码与哈希值是否匹配"""  
    max_length = 72  
    password_bytes = plain_password.encode("utf-8")  
    if len(password_bytes) > max_length:  
        password_bytes = password_bytes[:max_length]  
    return bcrypt.checkpw(password_bytes, hashed_password.encode("utf-8"))  
  
  
def create_access_token(data: dict) -> str:  
    """生成 JWT Access Token"""  
    to_encode = data.copy()  
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)  
    to_encode.update({"exp": expire})  
    encoded_jwt = jwt.encode(  
        to_encode,  
        settings.SECRET_KEY,  # ← 改这里  
        algorithm=settings.ALGORITHM,  # ← 改这里  
    )  
    return encoded_jwt  
  
  
def decode_access_token(token: str) -> dict:  
    """解析 JWT Token"""  
    return jwt.decode(  
        token,  
        settings.SECRET_KEY,  # ← 改这里  
        algorithms=[settings.ALGORITHM],  # ← 改这里  
    )  
