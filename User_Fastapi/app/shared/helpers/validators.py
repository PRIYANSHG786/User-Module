import re
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.modules.user.crud import user_crud

def validate_password_strength(password: str) -> None:
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters.")
    if not re.search(r"[A-Z]", password):
        raise HTTPException(status_code=400, detail="Password must contain at least one uppercase letter.")
    if not re.search(r"[a-z]", password):
        raise HTTPException(status_code=400, detail="Password must contain at least one lowercase letter.")
    if not re.search(r"[0-9]", password):
        raise HTTPException(status_code=400, detail="Password must contain at least one digit.")
    if not re.search(r"[!@#$%^&*]", password):
        raise HTTPException(status_code=400, detail="Password must contain a special character.")

#  Email Validator
def validate_email_format(email: str) -> None:
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    if not re.match(pattern, email):
        raise HTTPException(status_code=400, detail="Invalid email format.")

#  Username Validator
def validate_username(username: str) -> None:
    if len(username) < 3 or len(username) > 30:
        raise HTTPException(status_code=400, detail="Username must be between 3 and 30 characters.")
    if not re.match(r"^[a-zA-Z0-9_.-]+$", username):
        raise HTTPException(status_code=400, detail="Username can only contain letters, numbers, underscores, dots, or hyphens.")

#  Name Validator
def validate_name(name: str) -> None:
    if not name.replace(" ", "").isalpha():
        raise HTTPException(status_code=400, detail="Name must contain only alphabetic characters.")

#  Phone Number Validator (International)
def validate_phone_number(phone: str) -> None:
    pattern = r"^\+?[1-9]\d{7,14}$"
    if not re.match(pattern, phone):
        raise HTTPException(status_code=400, detail="Invalid phone number format.")

# Generic Min/Max Length Validator
def validate_length(field: str, min_len: int, max_len: int, field_name: str = "Field") -> None:
    if not (min_len <= len(field) <= max_len):
        raise HTTPException(status_code=400, detail=f"{field_name} must be between {min_len} and {max_len} characters.")

#  Required Field Validator
def validate_required_field(field: str, field_name: str = "Field") -> None:
    if not field or field.strip() == "":
        raise HTTPException(status_code=400, detail=f"{field_name} is required.")
