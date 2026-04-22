from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

# Schemas are like TypeScript interfaces
# They define what data looks like coming IN and going OUT of our API
# FastAPI uses these to automatically validate requests

# ─── BOOK SCHEMAS ────────────────────────────────────────

class BookCreate(BaseModel):
    title: str
    author: str
    isbn: str
    quantity: int = 1

class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    quantity: Optional[int] = None

class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    isbn: str
    quantity: int
    available: int
    created_at: datetime

    class Config:
        from_attributes = True

# ─── USER SCHEMAS ────────────────────────────────────────

class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    role: str = "member"

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

# ─── AUTH SCHEMAS ────────────────────────────────────────

class LoginRequest(BaseModel):
    email: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str

# ─── ISSUE SCHEMAS ───────────────────────────────────────

class IssueCreate(BaseModel):
    book_id: int
    user_id: int

class IssueResponse(BaseModel):
    id: int
    book_id: int
    user_id: int
    issued_at: datetime
    returned_at: Optional[datetime] = None
    is_returned: bool

    class Config:
        from_attributes = True