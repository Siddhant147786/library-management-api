from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from database import Base

# Each class here = one table in the database
# Each variable inside = one column in that table

class Book(Base):
    __tablename__ = "books"

    id        = Column(Integer, primary_key=True, index=True)
    title     = Column(String(255), nullable=False)
    author    = Column(String(255), nullable=False)
    isbn      = Column(String(20), unique=True, nullable=False)
    quantity  = Column(Integer, default=1)
    available = Column(Integer, default=1)
    created_at = Column(DateTime, server_default=func.now())

    # This links Book to Issue
    # One book can have many issues (borrowed multiple times)
    issues = relationship("Issue", back_populates="book")


class User(Base):
    __tablename__ = "users"

    id         = Column(Integer, primary_key=True, index=True)
    name       = Column(String(255), nullable=False)
    email      = Column(String(255), unique=True, nullable=False)
    password   = Column(String(255), nullable=False)
    role       = Column(String(20), default="member")
    created_at = Column(DateTime, server_default=func.now())

    # One user can have many issues (borrow multiple books)
    issues = relationship("Issue", back_populates="user")


class Issue(Base):
    __tablename__ = "issues"

    id          = Column(Integer, primary_key=True, index=True)
    book_id     = Column(Integer, ForeignKey("books.id"))
    user_id     = Column(Integer, ForeignKey("users.id"))
    issued_at   = Column(DateTime, server_default=func.now())
    returned_at = Column(DateTime, nullable=True)
    is_returned = Column(Boolean, default=False)

    # These link back to Book and User
    book = relationship("Book", back_populates="issues")
    user = relationship("User", back_populates="issues")