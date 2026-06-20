from typing import Optional

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class Book(Base):
    __tablename__ = "books"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    author: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    publication_year: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    genre: Mapped[str] = mapped_column(
        String(50),
        nullable=False
    )

    total_copies: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    available_copies: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

class Reader(Base):
    __tablename__ = "readers"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    full_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True
    )

    phone: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    registration_date: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

class Loan(Base):
    __tablename__ = "loans"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    book_id: Mapped[int] = mapped_column(
        ForeignKey("books.id"),
        nullable=False
    )

    reader_id: Mapped[int] = mapped_column(
        ForeignKey("readers.id"),
        nullable=False
    )

    issue_date: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    return_deadline: Mapped[str] = mapped_column(
        String(10),
        nullable=False
    )

    return_date: Mapped[Optional[str]] = mapped_column(
        String(10),
        nullable=True
    )