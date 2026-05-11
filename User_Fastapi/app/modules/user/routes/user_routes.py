from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import JSONResponse
from uuid import uuid4
from app.modules.user.schemas.user_schema import UserCreate, UserOut, Token, UserUpdate, LoginResponse, RegisterResponse, VerifyEmailResponse
from app.modules.user.crud import user_crud
from app.modules.user.services import auth_service
from app.core.database import SessionLocal
from app.shared.helpers.validators import (
    validate_password_strength,
    validate_email_format,
    validate_username,
    validate_required_field,
    validate_phone_number,
    validate_name,
    validate_length
)
from typing import List
from app.api.deps import get_db, get_current_user, role_required
from app.modules.user.schemas.user_schema import PaginatedUsersResponse
from fastapi import Query
from app.modules.user.models.user_model import User
from app.core.config import settings
import os
import shutil
from app.modules.user.schemas.user_schema import UserResponse
from app.modules.user.models.profile_model import Profile
from app.modules.user.crud.user_crud import get_user_by_username
from app.core.security import verify_password
from app.modules.user.schemas.profile_schema import ProfileResponse
from app.modules.user.services.email_verification_service import generate_verification_token
from app.modules.user.utils.email_sender import send_verification_email
from app.modules.user.services.email_verification_service import verify_email_token
from app.modules.user.services.password_reset_service import generate_reset_token, verify_reset_token
from app.modules.user.utils.pass_sender import send_reset_password_email
from app.modules.user.schemas.user_schema import ForgotPasswordResponse, ResetPasswordRequest, ResetPasswordResponse
from app.core.security import hash_password

router = APIRouter(prefix="/users", tags=["Users"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# new user registration route
@router.post("/register", response_model=RegisterResponse)
def register(
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    full_name: str = Form(...),
    phone_no: str = Form(None),
    profile_picture: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    """
    Register a new user and send a verification email.
    """

    # ✅ Required fields
    validate_required_field(username, "Username")
    validate_required_field(email, "Email")
    validate_required_field(password, "Password")
    validate_required_field(full_name, "Full name")

    # ✅ Validation
    validate_username(username)
    validate_email_format(email)
    validate_password_strength(password)
    validate_name(full_name)
    if phone_no:
        validate_phone_number(phone_no)
    validate_length(full_name, 2, 50, "Full name")

    # ✅ Normalize
    username = username.strip()
    email = email.strip().lower()

    # ✅ Uniqueness
    if user_crud.get_user_by_username(db, username):
        raise HTTPException(status_code=400, detail="Username already registered")
    if user_crud.get_user_by_email(db, email):
        raise HTTPException(status_code=400, detail="Email already registered")

    # ✅ Handle profile picture upload (if provided)
    profile_picture_path = None
    if profile_picture:
        upload_dir = "app/static/profile_pictures"
        os.makedirs(upload_dir, exist_ok=True)
        file_path = os.path.join(upload_dir, profile_picture.filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(profile_picture.file, buffer)
        profile_picture_path = file_path

    # ✅ Create user
    new_user = user_crud.create_user(
        db=db,
        username=username,
        email=email,
        password=password,
        phone_no=phone_no,
        full_name=full_name,
        profile_picture=profile_picture_path
    )

    # ✅ Create Profile
    profile = Profile(user_id=new_user.id, profile_picture=profile_picture_path)
    db.add(profile)
    db.commit()
    db.refresh(new_user)

    # ✅ Email Verification
    token = generate_verification_token(new_user.email)
    new_user.verification_token = token
    db.commit()

    verification_url = f"http://localhost:8000/users/verify?token={token}"

    send_verification_email(
        to_email=new_user.email,
        verification_url=verification_url
    )

    return RegisterResponse(
        message="Registration successful! Please verify your email before logging in.",
        user=UserOut.from_orm(new_user)
    )
    
# Login route - username or email-id 

@router.post("/login", response_model=LoginResponse)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Login user using either username or email.
    """

    username_or_email = form_data.username
    password = form_data.password

    # Try finding user by username first, then by email
    user = user_crud.get_user_by_username(db, username_or_email)
    if not user:
        user = user_crud.get_user_by_email(db, username_or_email)

    if not user:
        raise HTTPException(status_code=400, detail="Invalid username or email")

    # Verify password
    if not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect password")

    # Check if user is active
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Inactive user account")

    # Check if user has verified email
    if not user.is_verified:
        raise HTTPException(
            status_code=403,
            detail="Email not verified. Please verify your email before logging in."
        )

    # Generate JWT access token
    access_token = auth_service.login_for_access_token(user)

    # ✅ Return structured response with user info
    return LoginResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserOut.from_orm(user)  # 👈 Include serialized user data
    )


# list all users route with pagination444
@router.get("/all", response_model=List[UserResponse])
def list_all_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    users = db.query(User).offset(skip).limit(limit).all()
    return users

# admin route
@router.get("/admin-only")
def get_admin_data(dep=Depends(role_required("admin"))):
    return {"message": "You are an admin!"}

# current user details route
@router.get("/me", response_model=UserOut)
def get_current_user_details(current_user: User = Depends(get_current_user)):
    return current_user

# search by email route
@router.get("/search", response_model=UserOut)
def search_user_by_email(
    email: str = Query(..., title="Email to search"),
    db: Session = Depends(get_db),
    _=Depends(role_required("admin")),  # restrict access to admins
):
    user = user_crud.get_user_by_email(db, email=email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    return user


# @router.get("/search", response_model=PaginatedUsersResponse)
# def search_users(
    # query: str = Query(..., min_length=1, max_length=100),
    # page: int = Query(1, ge=1),
    # limit: int = Query(10, ge=1, le=100),
    # db: Session = Depends(get_db),
    # _=Depends(role_required("admin")),
# ):
    # offset = (page - 1) * limit
    # users, total = user_crud.search_users_by_query(
        # db, query=query, offset=offset, limit=limit
    # )
    # return {"items": users, "total": total, "page": page, "limit": limit}



# @router.get("search", response_model=PaginatedUsersResponse)
# def search_users(
# query: str = Query(..., description="Search by username or email"),
# offset: int = Query(0, ge=0, description="Pagination offset"),
# limit: int = Query(10, gt=0, le=100, description="Pagination limit"),
# db: Session = Depends(get_db)
# ):
# users, total = user_crud.search_users_by_query(db, query, offset, limit)
# return {
# "total": total,
# "offset": offset,
# "limit": limit,
# "results": users
# }

# delete route
@router.delete("/delete-account")
def delete_account(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Merge ensures the user object is bound to this session safely
    user = db.merge(current_user)
    user.is_active = False

    db.commit()
    db.refresh(user)

    return {
        "message": "Your account has been deactivated. You cannot log in anymore."
    }

# update route
@router.put("/update", response_model=UserOut)
def update_user(
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    updated_user = user_crud.update_user(db, current_user.id, user_data)
    if not updated_user:
        raise HTTPException(status_code=404, detail="User not found.")
    return updated_user

@router.get("/verify", response_model=VerifyEmailResponse)
def verify_email(token: str, db: Session = Depends(get_db)):
    """
    Verify a user's email address using the token sent via email.
    """
    email = verify_email_token(token)
    if not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid or expired token"
        )

    user = user_crud.get_user_by_email(db, email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    if user.is_verified:
        return VerifyEmailResponse(message="Email already verified.")

    user.is_verified = True
    user.verification_token = None
    db.commit()
    db.refresh(user)

    return VerifyEmailResponse(message="Email verified successfully!")

# ForgotPassword Route
@router.post("/forgot-password", response_model=ForgotPasswordResponse)
def forgot_password(
    email: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    Initiate a password reset by sending an email with reset link.
    """
    user = user_crud.get_user_by_email(db, email=email)
    if not user:
        # Don't reveal whether the email exists for security reasons
        return ForgotPasswordResponse(message="If the email exists, a password reset link has been sent.")

    # Generate reset token
    reset_token = generate_reset_token(user.email)
    user.password_reset_token = reset_token
    db.commit()

    reset_url = f"http://localhost:8000/users/reset-password?token={reset_token}"

    send_reset_password_email(to_email=user.email, reset_url=reset_url)

    return ForgotPasswordResponse(message="If the email exists, a password reset link has been sent.")

# Reset Password Route
@router.post("/reset-password", response_model=ResetPasswordResponse)
def reset_password(
    request: ResetPasswordRequest,
    db: Session = Depends(get_db)
):
    """
    Reset user's password using the token sent via email.
    """
    # Verify the token
    email = verify_reset_token(request.token)
    if not email:
        raise HTTPException(status_code=400, detail="Invalid or expired token")

    # Get the user
    user = user_crud.get_user_by_email(db, email=email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Validate password strength
    validate_password_strength(request.new_password)

    # Update password using existing hash_password function
    user.hashed_password = hash_password(request.new_password)
    user.password_reset_token = None  # clear token after reset
    db.commit()
    db.refresh(user)

    return ResetPasswordResponse(message="Password has been reset successfully.")














# ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
# UPLOAD_DIR = "app/static/profile_pictures"
# os.makedirs(UPLOAD_DIR, exist_ok=True)

# router = APIRouter(prefix="/profile", tags=["Profile"])

# @router.post("/upload-profile-picture")
# def upload_profile_picture(
    # file: UploadFile = File(...),
    # db: Session = Depends(get_db),
    # current_user: User = Depends(get_current_user),
# ):
    # if file.content_type not in ALLOWED_TYPES:
        # raise HTTPException(status_code=400, detail="Invalid image type.")
# 
    # Ensure directory exists
    # os.makedirs(UPLOAD_DIR, exist_ok=True)
# 
    # Generate a unique filename
    # file_ext = file.filename.split(".")[-1]
    # filename = f"{uuid4().hex}.{file_ext}"
    # filepath = os.path.join(UPLOAD_DIR, filename)
# 
    # try:
        # with open(filepath, "wb") as f:
            # f.write(file.file.read())
    # except Exception as e:
        # raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")
# 
    # ✅ Update user's profile (not user table)
    # profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    # if not profile:
        # raise HTTPException(status_code=404, detail="Profile not found.")
# 
    # profile.profile_picture = filename
    # db.commit()
    # db.refresh(profile)
# 
    # return JSONResponse(
        # status_code=200,
        # content={
            # "message": "Profile picture uploaded successfully.",
            # "filename": filename,
            # "url": f"/static/profile_pictures/{filename}",
        # },
    # )