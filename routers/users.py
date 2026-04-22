from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_user, get_admin_user, hash_password
import models
import schemas
from typing import List

router = APIRouter(prefix="/users", tags=["Users"])

# ─── GET ALL USERS ───────────────────────────────────────
# Only admins can see all users
@router.get("/", response_model=List[schemas.UserResponse])
def get_all_users(
    db: Session = Depends(get_db),
    current_user = Depends(get_admin_user)
):
    users = db.query(models.User).all()
    return users

# ─── GET SINGLE USER ─────────────────────────────────────
@router.get("/{user_id}", response_model=schemas.UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

# ─── GET MY PROFILE ──────────────────────────────────────
# Any logged in user can see their own profile
@router.get("/me/profile", response_model=schemas.UserResponse)
def get_my_profile(current_user = Depends(get_current_user)):
    return current_user

# ─── DELETE USER ─────────────────────────────────────────
# Only admins can delete users
@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_admin_user)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    db.delete(user)
    db.commit()
    return { "message": "User deleted successfully" }