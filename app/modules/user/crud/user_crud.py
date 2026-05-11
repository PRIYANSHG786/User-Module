from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.modules.user.models.user_model import User
from app.modules.user.schemas.user_schema import UserUpdate, UserCreate
from app.core.security import hash_password


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()


def create_user(
    db: Session,
    username: str,
    email: str,
    password: str,
    phone_no: Optional[str] = None,
    full_name: Optional[str] = None,
    profile_picture: Optional[str] = None
) -> User:
    hashed_password = hash_password(password)
    db_user = User(
        username=username,
        email=email,
        phone_no=phone_no,
        full_name=full_name,
        profile_picture=profile_picture,
        hashed_password=hashed_password
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def search_users_by_query(db: Session, query: str, offset: int, limit: int):
    q = db.query(User).filter(
        or_(User.email.ilike(f"%{query}%"), User.username.ilike(f"%{query}%"))
    )
    total = q.count()
    users = q.offset(offset).limit(limit).all()
    return users, total


def get_all_users(db: Session, skip: int = 0, limit: int = 10):
    return db.query(User).offset(skip).limit(limit).all()


def update_user(db: Session, user_id: int, user_data: UserUpdate) -> Optional[User]:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        return None
    for field, value in user_data.dict(exclude_unset=True).items():
        setattr(user, field, value)
    db.commit()
    db.refresh(user)
    return user
