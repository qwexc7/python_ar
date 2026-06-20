from datetime import date

from fastapi import Depends, FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

import models
import schemas
from database import Base, engine, get_db


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Library API",
    description="REST API для управления библиотекой",
    version="1.0"
)


def error_response(
    status_code: int,
    reason: str
):
    return JSONResponse(
        status_code=status_code,
        content={
            "status": status_code,
            "reason": reason
        }
    )

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request,
    exc: RequestValidationError
):
    error = exc.errors()[0]

    location = error.get("loc", ())
    error_type = error.get("type", "")
    message = error.get("msg", "Invalid value")

    field = "request"

    for item in reversed(location):
        if item not in ("body", "query", "path"):
            field = str(item)
            break

    if error_type == "missing":
        reason = f"Field '{field}' is required"
    elif field == "request":
        reason = message.replace("Value error, ", "")
    else:
        reason = f"Field '{field}': {message}"

    return JSONResponse(
        status_code=400,
        content={
            "status": 400,
            "reason": reason
        }
    )

@app.exception_handler(Exception)
async def internal_server_error_handler(
    request: Request,
    exc: Exception
):
    return JSONResponse(
        status_code=500,
        content={
            "status": 500,
            "reason": str(exc)
        }
    )


@app.get("/")
def root():
    return {
        "message": "Library API is working"
    }


@app.get(
    "/api/books",
    response_model=schemas.BookListResponse
)
def get_books(
    db: Session = Depends(get_db)
):
    books = db.query(models.Book).all()

    return {
        "list": books
    }


@app.get(
    "/api/books/{book_id}",
    response_model=schemas.BookSingleResponse
)
def get_book(
    book_id: int,
    db: Session = Depends(get_db)
):
    book = (
        db.query(models.Book)
        .filter(models.Book.id == book_id)
        .first()
    )

    if book is None:
        return error_response(
            status_code=404,
            reason=f"Book with id {book_id} was not found"
        )

    return {
        "book": book
    }


@app.post(
    "/api/books",
    response_model=schemas.BookSingleResponse
)
def create_book(
    book: schemas.BookCreate,
    db: Session = Depends(get_db)
):
    new_book = models.Book(
        **book.model_dump()
    )

    db.add(new_book)
    db.commit()
    db.refresh(new_book)

    return {
        "book": new_book
    }


@app.patch(
    "/api/books/{book_id}",
    response_model=schemas.BookSingleResponse
)
def update_book(
    book_id: int,
    book_update: schemas.BookUpdate,
    db: Session = Depends(get_db)
):
    book = (
        db.query(models.Book)
        .filter(models.Book.id == book_id)
        .first()
    )

    if book is None:
        return error_response(
            status_code=404,
            reason=f"Book with id {book_id} was not found"
        )

    update_data = book_update.model_dump(
        exclude_unset=True
    )

    new_total_copies = update_data.get(
        "total_copies",
        book.total_copies
    )

    new_available_copies = update_data.get(
        "available_copies",
        book.available_copies
    )

    if new_available_copies > new_total_copies:
        return error_response(
            status_code=400,
            reason=(
                "Field 'available_copies' cannot "
                "exceed 'total_copies'"
            )
        )

    for field, value in update_data.items():
        setattr(book, field, value)

    db.commit()
    db.refresh(book)

    return {
        "book": book
    }


@app.delete(
    "/api/books/{book_id}",
    status_code=status.HTTP_202_ACCEPTED
)
def delete_book(
    book_id: int,
    db: Session = Depends(get_db)
):
    book = (
        db.query(models.Book)
        .filter(models.Book.id == book_id)
        .first()
    )

    if book is None:
        return error_response(
            status_code=404,
            reason=f"Book with id {book_id} was not found"
        )

    db.delete(book)
    db.commit()

    return {
        "message": f"Book with id {book_id} was deleted"
    }

@app.get(
    "/api/readers",
    response_model=schemas.ReaderListResponse
)
def get_readers(
    db: Session = Depends(get_db)
):
    readers = db.query(models.Reader).all()

    return {
        "list": readers
    }

@app.get(
    "/api/readers/{reader_id}",
    response_model=schemas.ReaderSingleResponse
)
def get_reader(
    reader_id: int,
    db: Session = Depends(get_db)
):
    reader = (
        db.query(models.Reader)
        .filter(models.Reader.id == reader_id)
        .first()
    )

    if reader is None:
        return error_response(
            status_code=404,
            reason=f"Reader with id {reader_id} was not found"
        )

    return {
        "reader": reader
    }

@app.post(
    "/api/readers",
    response_model=schemas.ReaderSingleResponse
)
def create_reader(
    reader: schemas.ReaderCreate,
    db: Session = Depends(get_db)
):
    existing_reader = (
        db.query(models.Reader)
        .filter(models.Reader.email == str(reader.email))
        .first()
    )

    if existing_reader is not None:
        return error_response(
            status_code=400,
            reason="Reader with this email already exists"
        )

    new_reader = models.Reader(
        full_name=reader.full_name,
        email=str(reader.email),
        phone=reader.phone,
        registration_date=str(reader.registration_date)
    )

    db.add(new_reader)
    db.commit()
    db.refresh(new_reader)

    return {
        "reader": new_reader
    }

@app.patch(
    "/api/readers/{reader_id}",
    response_model=schemas.ReaderSingleResponse
)
def update_reader(
    reader_id: int,
    reader_update: schemas.ReaderUpdate,
    db: Session = Depends(get_db)
):
    reader = (
        db.query(models.Reader)
        .filter(models.Reader.id == reader_id)
        .first()
    )

    if reader is None:
        return error_response(
            status_code=404,
            reason=f"Reader with id {reader_id} was not found"
        )

    update_data = reader_update.model_dump(
        exclude_unset=True
    )

    if "email" in update_data:
        new_email = str(update_data["email"])

        reader_with_email = (
            db.query(models.Reader)
            .filter(
                models.Reader.email == new_email,
                models.Reader.id != reader_id
            )
            .first()
        )

        if reader_with_email is not None:
            return error_response(
                status_code=400,
                reason="Reader with this email already exists"
            )

        update_data["email"] = new_email

    if "registration_date" in update_data:
        update_data["registration_date"] = str(
            update_data["registration_date"]
        )

    for field, value in update_data.items():
        setattr(reader, field, value)

    db.commit()
    db.refresh(reader)

    return {
        "reader": reader
    }

@app.delete(
    "/api/readers/{reader_id}",
    status_code=status.HTTP_202_ACCEPTED
)
def delete_reader(
    reader_id: int,
    db: Session = Depends(get_db)
):
    reader = (
        db.query(models.Reader)
        .filter(models.Reader.id == reader_id)
        .first()
    )

    if reader is None:
        return error_response(
            status_code=404,
            reason=f"Reader with id {reader_id} was not found"
        )

    db.delete(reader)
    db.commit()

    return {
        "message": f"Reader with id {reader_id} was deleted"
    }

@app.get(
    "/api/loans",
    response_model=schemas.LoanListResponse
)
def get_loans(
    db: Session = Depends(get_db)
):
    loans = db.query(models.Loan).all()

    return {
        "list": loans
    }

@app.get(
    "/api/loans/{loan_id}",
    response_model=schemas.LoanSingleResponse
)
def get_loan(
    loan_id: int,
    db: Session = Depends(get_db)
):
    loan = (
        db.query(models.Loan)
        .filter(models.Loan.id == loan_id)
        .first()
    )

    if loan is None:
        return error_response(
            status_code=404,
            reason=f"Loan with id {loan_id} was not found"
        )

    return {
        "loan": loan
    }

@app.post(
    "/api/loans",
    response_model=schemas.LoanSingleResponse
)
def create_loan(
    loan: schemas.LoanCreate,
    db: Session = Depends(get_db)
):
    book = (
        db.query(models.Book)
        .filter(models.Book.id == loan.book_id)
        .first()
    )

    if book is None:
        return error_response(
            status_code=404,
            reason=f"Book with id {loan.book_id} was not found"
        )

    reader = (
        db.query(models.Reader)
        .filter(models.Reader.id == loan.reader_id)
        .first()
    )

    if reader is None:
        return error_response(
            status_code=404,
            reason=f"Reader with id {loan.reader_id} was not found"
        )

    if book.available_copies <= 0:
        return error_response(
            status_code=400,
            reason="No available copies of this book"
        )

    active_loan = (
        db.query(models.Loan)
        .filter(
            models.Loan.book_id == loan.book_id,
            models.Loan.reader_id == loan.reader_id,
            models.Loan.return_date.is_(None)
        )
        .first()
    )

    if active_loan is not None:
        return error_response(
            status_code=400,
            reason="Reader already has this book"
        )

    new_loan = models.Loan(
        book_id=loan.book_id,
        reader_id=loan.reader_id,
        issue_date=str(loan.issue_date),
        return_deadline=str(loan.return_deadline),
        return_date=None
    )

    book.available_copies -= 1

    db.add(new_loan)
    db.commit()
    db.refresh(new_loan)

    return {
        "loan": new_loan
    }

@app.patch(
    "/api/loans/{loan_id}",
    response_model=schemas.LoanSingleResponse
)
def update_loan(
    loan_id: int,
    loan_update: schemas.LoanUpdate,
    db: Session = Depends(get_db)
):
    loan = (
        db.query(models.Loan)
        .filter(models.Loan.id == loan_id)
        .first()
    )

    if loan is None:
        return error_response(
            status_code=404,
            reason=f"Loan with id {loan_id} was not found"
        )

    update_data = loan_update.model_dump(
        exclude_unset=True
    )

    if not update_data:
        return {
            "loan": loan
        }

    new_book_id = update_data.get(
        "book_id",
        loan.book_id
    )

    new_reader_id = update_data.get(
        "reader_id",
        loan.reader_id
    )

    new_issue_date = update_data.get(
        "issue_date",
        date.fromisoformat(loan.issue_date)
    )

    new_return_deadline = update_data.get(
        "return_deadline",
        date.fromisoformat(loan.return_deadline)
    )

    if "return_date" in update_data:
        new_return_date = update_data["return_date"]
    elif loan.return_date is not None:
        new_return_date = date.fromisoformat(
            loan.return_date
        )
    else:
        new_return_date = None

    if new_return_deadline <= new_issue_date:
        return error_response(
            status_code=400,
            reason=(
                "Field 'return_deadline' should be "
                "later than 'issue_date'"
            )
        )

    if (
        new_return_date is not None
        and new_return_date < new_issue_date
    ):
        return error_response(
            status_code=400,
            reason=(
                "Field 'return_date' cannot be "
                "earlier than 'issue_date'"
            )
        )

    new_book = (
        db.query(models.Book)
        .filter(models.Book.id == new_book_id)
        .first()
    )

    if new_book is None:
        return error_response(
            status_code=404,
            reason=f"Book with id {new_book_id} was not found"
        )

    new_reader = (
        db.query(models.Reader)
        .filter(models.Reader.id == new_reader_id)
        .first()
    )

    if new_reader is None:
        return error_response(
            status_code=404,
            reason=f"Reader with id {new_reader_id} was not found"
        )

    if (
        "return_date" in update_data
        and loan.return_date is not None
        and new_return_date is not None
    ):
        return error_response(
            status_code=400,
            reason="This book has already been returned"
        )

    old_book = (
        db.query(models.Book)
        .filter(models.Book.id == loan.book_id)
        .first()
    )

    old_loan_is_active = loan.return_date is None
    new_loan_is_active = new_return_date is None

    if new_loan_is_active:
        active_loan = (
            db.query(models.Loan)
            .filter(
                models.Loan.book_id == new_book_id,
                models.Loan.reader_id == new_reader_id,
                models.Loan.return_date.is_(None),
                models.Loan.id != loan_id
            )
            .first()
        )

        if active_loan is not None:
            return error_response(
                status_code=400,
                reason="Reader already has this book"
            )

        available_copies = new_book.available_copies

        if (
            old_loan_is_active
            and old_book.id == new_book.id
        ):
            available_copies += 1

        if available_copies <= 0:
            return error_response(
                status_code=400,
                reason="No available copies of this book"
            )

    if old_loan_is_active:
        old_book.available_copies += 1

    if new_loan_is_active:
        new_book.available_copies -= 1

    loan.book_id = new_book_id
    loan.reader_id = new_reader_id
    loan.issue_date = str(new_issue_date)
    loan.return_deadline = str(new_return_deadline)

    if new_return_date is None:
        loan.return_date = None
    else:
        loan.return_date = str(new_return_date)

    db.commit()
    db.refresh(loan)

    return {
        "loan": loan
    }

@app.delete(
    "/api/loans/{loan_id}",
    status_code=status.HTTP_202_ACCEPTED
)
def delete_loan(
    loan_id: int,
    db: Session = Depends(get_db)
):
    loan = (
        db.query(models.Loan)
        .filter(models.Loan.id == loan_id)
        .first()
    )

    if loan is None:
        return error_response(
            status_code=404,
            reason=f"Loan with id {loan_id} was not found"
        )

    if loan.return_date is None:
        book = (
            db.query(models.Book)
            .filter(models.Book.id == loan.book_id)
            .first()
        )

        if book is not None:
            book.available_copies += 1

    db.delete(loan)
    db.commit()

    return {
        "message": f"Loan with id {loan_id} was deleted"
    }


