from typing import Optional
from datetime import date

from pydantic import (BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator)


class BookCreate(BaseModel):
    title: str = Field(
        min_length=1,
        max_length=100
    )

    author: str = Field(
        min_length=1,
        max_length=100
    )

    publication_year: int = Field(
        ge=1450
    )

    genre: str = Field(
        min_length=1,
        max_length=50
    )

    total_copies: int = Field(
        ge=1,
        le=100
    )

    available_copies: int = Field(
        ge=0,
        le=100
    )

    @field_validator("publication_year")
    @classmethod
    def validate_publication_year(
        cls,
        value: int
    ):
        current_year = date.today().year

        if value > current_year:
            raise ValueError(
                f"publication_year cannot be greater than {current_year}"
            )

        return value

    @model_validator(mode="after")
    def validate_available_copies(self):
        if self.available_copies > self.total_copies:
            raise ValueError(
                "available_copies cannot exceed total_copies"
            )

        return self


class BookUpdate(BaseModel):
    title: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    author: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    publication_year: Optional[int] = Field(
        default=None,
        ge=1450
    )

    genre: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=50
    )

    total_copies: Optional[int] = Field(
        default=None,
        ge=1,
        le=100
    )

    available_copies: Optional[int] = Field(
        default=None,
        ge=0,
        le=100
    )

    @field_validator("publication_year")
    @classmethod
    def validate_publication_year(
        cls,
        value: Optional[int]
    ):
        if value is None:
            return value

        current_year = date.today().year

        if value > current_year:
            raise ValueError(
                f"publication_year cannot be greater than {current_year}"
            )

        return value

class BookResponse(BookCreate):
    id: int

    model_config = ConfigDict(
        from_attributes=True
    )


class BookSingleResponse(BaseModel):
    book: BookResponse


class BookListResponse(BaseModel):
    list: list[BookResponse]

class ReaderCreate(BaseModel):
    full_name: str = Field(
        min_length=1,
        max_length=100
    )

    email: EmailStr

    phone: str = Field(
        min_length=5,
        max_length=20
    )

    registration_date: date


class ReaderUpdate(BaseModel):
    full_name: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    email: Optional[EmailStr] = None

    phone: Optional[str] = Field(
        default=None,
        min_length=5,
        max_length=20
    )

    registration_date: Optional[date] = None


class ReaderResponse(ReaderCreate):
    id: int

    model_config = ConfigDict(
        from_attributes=True
    )


class ReaderSingleResponse(BaseModel):
    reader: ReaderResponse


class ReaderListResponse(BaseModel):
    list: list[ReaderResponse]

class LoanCreate(BaseModel):
    book_id: int = Field(ge=1)
    reader_id: int = Field(ge=1)
    issue_date: date
    return_deadline: date

    @model_validator(mode="after")
    def validate_dates(self):
        if self.return_deadline <= self.issue_date:
            raise ValueError(
                "return_deadline should be later than issue_date"
            )

        return self


class LoanUpdate(BaseModel):
    book_id: Optional[int] = Field(
        default=None,
        ge=1
    )

    reader_id: Optional[int] = Field(
        default=None,
        ge=1
    )

    issue_date: Optional[date] = None
    return_deadline: Optional[date] = None
    return_date: Optional[date] = None


class LoanResponse(LoanCreate):
    id: int
    return_date: Optional[date] = None

    model_config = ConfigDict(
        from_attributes=True
    )


class LoanSingleResponse(BaseModel):
    loan: LoanResponse


class LoanListResponse(BaseModel):
    list: list[LoanResponse]