from pydantic import BaseModel, EmailStr, ConfigDict
from typing import List, Optional


# -------------------------
# 🧩 User Creation Schema
# -------------------------
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    phone_no: Optional[str] = None
    full_name: Optional[str] = None
    profile_picture: Optional[str] = None


# -------------------------
# 🧩 User Output Schema
# -------------------------
class UserOut(BaseModel):
    id: int
    username: str
    email: EmailStr
    phone_no: Optional[str] = None
    full_name: Optional[str] = None
    profile_picture: Optional[str] = None
    role: str
    is_active: bool
    is_verified: bool 

    # ✅ Pydantic v2 way to allow ORM mapping
    model_config = ConfigDict(from_attributes=True)


# -------------------------
# 🧩 Token Schemas
# -------------------------
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    username: Optional[str] = None


# -------------------------
# 🧩 Pagination Schema
# -------------------------
class PaginatedUsersResponse(BaseModel):
    items: List[UserOut]
    total: int
    page: int
    limit: int


# -------------------------
# 🧩 User Update Schema
# -------------------------
class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None
    role: Optional[str] = None


# -------------------------
# 🧩 Simple User Response
# -------------------------
class UserResponse(BaseModel):
    id: int
    username: str
    email: Optional[EmailStr] = None
    profile_picture_url: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


# -------------------------
# 🧩 Login Response Schema
# -------------------------
class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut  # 👈 include the user object

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                "token_type": "bearer",
                "user": {
                    "id": 1,
                    "username": "johndoe",
                    "email": "johndoe@example.com",
                    "full_name": "John Doe",
                    "is_active": True
                }
            }
        }
    )

class RegisterResponse(BaseModel):
    message: str
    user: UserOut

class VerifyEmailResponse(BaseModel):
    message: str

# ------------------------
# ForgotPassword Schema
# ------------------------
class ForgotPasswordResponse(BaseModel):
    message: str

# ------------------------
# ResetPassword Schema
# ------------------------
class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str

class ResetPasswordResponse(BaseModel):
    message: str