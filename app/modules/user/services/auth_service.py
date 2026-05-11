from sqlalchemy.orm import Session
from app.modules.user.crud.user_crud import get_user_by_username
from app.core.security import verify_password, create_access_token
from app.core.config import settings
from datetime import timedelta
from fastapi import HTTPException, status


def authenticate_user(db: Session, username: str, password: str):
    # 1️⃣ Check if user exists
    user = get_user_by_username(db, username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not registered"
        )

    # 2️⃣ Check if account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This account has been deactivated. Please register as a new user."
        )

    # 3️⃣ Verify password
    if not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )

    # ✅ Authentication successful
    return user

def login_for_access_token(user):
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    return create_access_token(data={
        "sub": user.username,
        "role": user.role  # <--- Include role
    }, expires_delta=access_token_expires)
