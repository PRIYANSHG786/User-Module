from fastapi import APIRouter, Depends, HTTPException, File, UploadFile
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.modules.user.models.profile_model import Profile
from app.modules.user.models.user_model import User
from app.modules.user.schemas.profile_schema import ProfileResponse
from fastapi.responses import JSONResponse
import os
from uuid import uuid4

router = APIRouter(prefix="/profile", tags=["Profile"])

# view profile route
@router.get("/view", response_model=ProfileResponse)
def view_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),  # used to get user.id only
):
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()

    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")

    profile_url = (
        f"/static/profile_pictures/{profile.profile_picture}"
        if profile.profile_picture else None
    )

    return ProfileResponse(
        profile_picture_url=profile_url,
    )

# create profile route
@router.post("/create", response_model=ProfileResponse)
def create_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    existing = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Profile already exists.")

    profile = Profile(user_id=current_user.id, profile_picture=None)
    db.add(profile)
    db.commit()
    db.refresh(profile)

    return ProfileResponse(profile_picture_url=None)

# router = APIRouter(prefix="/profile", tags=["Profile"])
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
UPLOAD_DIR = "app/static/profile_pictures"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload-profile-picture")
def upload_profile_picture(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail="Invalid image type.")

    # Ensure directory exists
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    # Generate a unique filename
    file_ext = file.filename.split(".")[-1]
    filename = f"{uuid4().hex}.{file_ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)

    try:
        with open(filepath, "wb") as f:
            f.write(file.file.read())
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File upload failed: {str(e)}")

    # ✅ Update user's profile (not user table)
    profile = db.query(Profile).filter(Profile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found.")

    profile.profile_picture = filename
    db.commit()
    db.refresh(profile)

    return JSONResponse(
        status_code=200,
        content={
            "message": "Profile picture uploaded successfully.",
            "filename": filename,
            "url": f"/static/profile_pictures/{filename}",
        },
    )