from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from app.core.database import Base
from sqlalchemy.sql import func

class User(Base):
    __tablename__ = "users"
    __table_args__ = {"extend_existing": True}

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone_no = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=False)
    profile_picture = Column(String, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(String, default="user")

    # ✅ Email verification fields
    is_verified = Column(Boolean, default=False, nullable=False)
    verification_token = Column(String, nullable=True)

    # ✅ Soft delete + timestamps
    is_active = Column(Boolean, nullable=False, default=True, server_default='true')
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
