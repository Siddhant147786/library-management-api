from datetime import datetime, timedelta
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from database import get_db
import models
import os
from dotenv import load_dotenv

load_dotenv()

# ─── CONFIGURATION ───────────────────────────────────────
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM  = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))

# ─── PASSWORD HASHING ────────────────────────────────────
# CryptContext handles password hashing using bcrypt
# bcrypt is a one way hashing algorithm
# one way means: password → hash is easy
#                hash → password is IMPOSSIBLE
# So even if database is stolen, passwords are safe
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def hash_password(password: str) -> str:
    # Converts plain password to hash
    # "mypassword123" → "$2b$12$abc123xyz..."
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Checks if plain password matches the hash
    # Used during login
    return pwd_context.verify(plain_password, hashed_password)

# ─── JWT TOKEN ───────────────────────────────────────────
def create_access_token(data: dict) -> str:
    # Make a copy of data so we don't modify original
    to_encode = data.copy()

    # Set expiry time
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})

    # Create the JWT token signed with our SECRET_KEY
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# ─── TOKEN VERIFICATION ──────────────────────────────────
# OAuth2PasswordBearer tells FastAPI to look for the token
# in the Authorization header of every request
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    # This runs on every protected endpoint
    # It checks if the token is valid and returns the user

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        # Decode the token using our SECRET_KEY
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])

        # Get user email from token payload
        email: str = payload.get("sub")
        if email is None:
            raise credentials_exception

    except JWTError:
        raise credentials_exception

    # Find the user in database
    user = db.query(models.User).filter(models.User.email == email).first()
    if user is None:
        raise credentials_exception

    return user

def get_admin_user(current_user = Depends(get_current_user)):
    # Extra check — only admins can access certain endpoints
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can perform this action"
        )
    return current_user