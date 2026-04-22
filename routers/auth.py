from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from database import get_db
import models
import schemas
from auth import hash_password, verify_password, create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])

# ─── REGISTER ────────────────────────────────────────────
@router.post("/register", response_model=schemas.UserResponse)
def register(user_data: schemas.UserCreate, db: Session = Depends(get_db)):

    existing_user = db.query(models.User).filter(
        models.User.email == user_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )

    hashed = hash_password(user_data.password)

    new_user = models.User(
        name     = user_data.name,
        email    = user_data.email,
        password = hashed,
        role     = user_data.role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

# ─── LOGIN ───────────────────────────────────────────────
# OAuth2PasswordRequestForm reads username/password from form data
# This is what the Authorize button in docs sends
@router.post("/login", response_model=schemas.Token)
def login(
    # This automatically reads the form from the Authorize button
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    # form_data.username contains the email
    # (OAuth2 standard calls it username but we use email)
    user = db.query(models.User).filter(
        models.User.email == form_data.username
    ).first()

    if not user or not verify_password(form_data.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    access_token = create_access_token(data={"sub": user.email})

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }