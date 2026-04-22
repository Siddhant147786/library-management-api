from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from auth import get_current_user, get_admin_user
import models
import schemas
from typing import List

router = APIRouter(prefix="/books", tags=["Books"])

# ─── GET ALL BOOKS ───────────────────────────────────────
# Anyone logged in can see all books
@router.get("/", response_model=List[schemas.BookResponse])
def get_all_books(
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    books = db.query(models.Book).all()
    return books

# ─── GET SINGLE BOOK ─────────────────────────────────────
@router.get("/{book_id}", response_model=schemas.BookResponse)
def get_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()

    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )
    return book

# ─── CREATE BOOK ─────────────────────────────────────────
# Only admins can add books
@router.post("/", response_model=schemas.BookResponse, status_code=201)
def create_book(
    book_data: schemas.BookCreate,
    db: Session = Depends(get_db),
    current_user = Depends(get_admin_user)
):
    # Check if ISBN already exists
    existing = db.query(models.Book).filter(
        models.Book.isbn == book_data.isbn
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Book with this ISBN already exists"
        )

    new_book = models.Book(
        title     = book_data.title,
        author    = book_data.author,
        isbn      = book_data.isbn,
        quantity  = book_data.quantity,
        available = book_data.quantity
    )

    db.add(new_book)
    db.commit()
    db.refresh(new_book)
    return new_book

# ─── UPDATE BOOK ─────────────────────────────────────────
# Only admins can update books
@router.put("/{book_id}", response_model=schemas.BookResponse)
def update_book(
    book_id: int,
    book_data: schemas.BookUpdate,
    db: Session = Depends(get_db),
    current_user = Depends(get_admin_user)
):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()

    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )

    # Only update fields that were actually sent
    # If title is None it means user did not send it so keep old value
    if book_data.title is not None:
        book.title = book_data.title
    if book_data.author is not None:
        book.author = book_data.author
    if book_data.quantity is not None:
        book.quantity = book_data.quantity

    db.commit()
    db.refresh(book)
    return book

# ─── DELETE BOOK ─────────────────────────────────────────
# Only admins can delete books
@router.delete("/{book_id}")
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user = Depends(get_admin_user)
):
    book = db.query(models.Book).filter(models.Book.id == book_id).first()

    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Book not found"
        )

    db.delete(book)
    db.commit()
    return { "message": "Book deleted successfully" }