from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import JWTError, jwt

from app.core.database import SessionLocal
from app.core.config import settings
from app.core.security import decode_access_token
from app.modules.user.crud.user_crud import get_user_by_username
from app.modules.user.models.user_model import User
from app.modules.user.schemas.user_schema import TokenData

# ✅ OAuth2 scheme setup
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/users/login")


# ✅ Database session dependency
def get_db() -> Session:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ✅ Get user role (optional)
def get_current_user_role(token: str = Depends(oauth2_scheme)) -> str:
    payload = decode_access_token(token)
    if not payload or "role" not in payload:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Role not found in token."
        )
    return payload["role"]


# ✅ Role-based dependency generator
def role_required(required_role: str):
    def dependency(role: str = Depends(get_current_user_role)):
        if role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Operation not permitted."
            )
        return role
    return dependency


# 🚨 FIXED: Properly decode token and return ORM user
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    payload = decode_access_token(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token.",
        )

    username: str = payload.get("sub")  # 'sub' must contain username or user_id
    if username is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token payload (no 'sub').",
        )

    user = get_user_by_username(db, username=username)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found.",
        )

    return user
