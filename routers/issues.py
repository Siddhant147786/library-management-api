from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_user, get_admin_user
import models
import schemas
from typing import List
from datetime import datetime

router = APIRouter(prefix="/issues", tags=["Issues"])

# ─── ISSUE A BOOK ────────────────────────────────────────
@router.post("/", response_model=schemas.IssueResponse, status_code=201)
def issue_book(
    issue_data: schemas.IssueCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_admin_user)
):
    # Check if book exists
    book = db.query(models.Book).filter(
        models.Book.id == issue_data.book_id
    ).first()

    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )

    # Check if book is available
    if book.available <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No copies available for this book"
        )

    # Check if user exists
    user = db.query(models.User).filter(
        models.User.id == issue_data.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Check if user already has this book
    existing_issue = db.query(models.Issue).filter(
        models.Issue.book_id == issue_data.book_id,
        models.Issue.user_id == issue_data.user_id,
        models.Issue.is_returned == False
    ).first()

    if existing_issue:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already has this book issued"
        )

    # Create the issue record
    new_issue = models.Issue(
        book_id = issue_data.book_id,
        user_id = issue_data.user_id
    )

    # Decrease available count by 1
    book.available -= 1

    db.add(new_issue)
    db.commit()
    db.refresh(new_issue)
    return new_issue

# ─── RETURN A BOOK ───────────────────────────────────────
@router.patch("/{issue_id}/return", response_model=schemas.IssueResponse)
def return_book(
    issue_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_admin_user)
):
    # Find the issue record
    issue = db.query(models.Issue).filter(
        models.Issue.id == issue_id
    ).first()

    if not issue:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Issue record not found"
        )

    # Check if already returned
    if issue.is_returned:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Book already returned"
        )

    # Mark as returned
    issue.is_returned = True
    issue.returned_at = datetime.utcnow()

    # Increase available count by 1
    book = db.query(models.Book).filter(
        models.Book.id == issue.book_id
    ).first()
    book.available += 1

    db.commit()
    db.refresh(issue)
    return issue

# ─── GET ALL ISSUES ──────────────────────────────────────
@router.get("/", response_model=List[schemas.IssueResponse])
def get_all_issues(
    db: Session = Depends(get_db),
    current_user = Depends(get_admin_user)
):
    issues = db.query(models.Issue).all()
    return issues

# ─── GET ACTIVE ISSUES ───────────────────────────────────
# Books that are currently issued and not returned
@router.get("/active", response_model=List[schemas.IssueResponse])
def get_active_issues(
    db: Session = Depends(get_db),
    current_user = Depends(get_admin_user)
):
    issues = db.query(models.Issue).filter(
        models.Issue.is_returned == False
    ).all()
    return issues