VALID_BOOK = {
    "title": "Мастер и Маргарита",
    "author": "Михаил Булгаков",
    "publication_year": 2006,
    "genre": "Роман",
    "total_copies": 2,
    "available_copies": 2
}

VALID_READER = {
    "full_name": "Прудий Ярослав Романович",
    "email": "prudiy@example.com",
    "phone": "+79991234567",
    "registration_date": "2026-06-01"
}

VALID_LOAN = {
    "book_id": 1,
    "reader_id": 1,
    "issue_date": "2026-05-30",
    "return_deadline": "2026-07-04"
}


def create_book(client, available_copies=2):
    book = VALID_BOOK.copy()
    book["available_copies"] = available_copies

    response = client.post(
        "/api/books",
        json=book
    )

    assert response.status_code == 200

    return response.json()["book"]


def create_reader(client):
    response = client.post(
        "/api/readers",
        json=VALID_READER
    )

    assert response.status_code == 200

    return response.json()["reader"]


def prepare_library(client):
    book = create_book(client)
    reader = create_reader(client)

    return book, reader


def test_create_loan(client):
    book, reader = prepare_library(client)

    response = client.post(
        "/api/loans",
        json={
            "book_id": book["id"],
            "reader_id": reader["id"],
            "issue_date": "2026-05-30",
            "return_deadline": "2026-07-04"
        }
    )

    assert response.status_code == 200

    loan = response.json()["loan"]

    assert loan["id"] == 1
    assert loan["book_id"] == book["id"]
    assert loan["reader_id"] == reader["id"]
    assert loan["issue_date"] == "2026-05-30"
    assert loan["return_date"] is None

    book_response = client.get(
        f"/api/books/{book['id']}"
    )

    assert (
        book_response.json()["book"]["available_copies"]
        == 1
    )


def test_get_loans(client):
    prepare_library(client)

    client.post(
        "/api/loans",
        json=VALID_LOAN
    )

    response = client.get(
        "/api/loans"
    )

    assert response.status_code == 200
    assert len(response.json()["list"]) == 1
    assert response.json()["list"][0]["book_id"] == 1
    assert (
        response.json()["list"][0]["issue_date"]
        == "2026-05-30"
    )


def test_get_loan_by_id(client):
    prepare_library(client)

    create_response = client.post(
        "/api/loans",
        json=VALID_LOAN
    )

    loan_id = create_response.json()["loan"]["id"]

    response = client.get(
        f"/api/loans/{loan_id}"
    )

    assert response.status_code == 200
    assert response.json()["loan"]["id"] == loan_id


def test_get_missing_loan(client):
    response = client.get(
        "/api/loans/999"
    )

    assert response.status_code == 404

    assert response.json() == {
        "status": 404,
        "reason": "Loan with id 999 was not found"
    }


def test_create_loan_with_missing_book(client):
    create_reader(client)

    response = client.post(
        "/api/loans",
        json={
            "book_id": 999,
            "reader_id": 1,
            "issue_date": "2026-05-30",
            "return_deadline": "2026-07-04"
        }
    )

    assert response.status_code == 404

    assert response.json() == {
        "status": 404,
        "reason": "Book with id 999 was not found"
    }


def test_create_loan_with_missing_reader(client):
    create_book(client)

    response = client.post(
        "/api/loans",
        json={
            "book_id": 1,
            "reader_id": 999,
            "issue_date": "2026-05-30",
            "return_deadline": "2026-07-04"
        }
    )

    assert response.status_code == 404

    assert response.json() == {
        "status": 404,
        "reason": "Reader with id 999 was not found"
    }


def test_create_loan_without_available_copies(client):
    create_book(
        client,
        available_copies=0
    )

    create_reader(client)

    response = client.post(
        "/api/loans",
        json=VALID_LOAN
    )

    assert response.status_code == 400

    assert response.json() == {
        "status": 400,
        "reason": "No available copies of this book"
    }


def test_reader_cannot_take_same_book_twice(client):
    prepare_library(client)

    first_response = client.post(
        "/api/loans",
        json=VALID_LOAN
    )

    assert first_response.status_code == 200

    second_response = client.post(
        "/api/loans",
        json=VALID_LOAN
    )

    assert second_response.status_code == 400

    assert second_response.json() == {
        "status": 400,
        "reason": "Reader already has this book"
    }


def test_return_book(client):
    book, reader = prepare_library(client)

    create_response = client.post(
        "/api/loans",
        json={
            "book_id": book["id"],
            "reader_id": reader["id"],
            "issue_date": "2026-05-30",
            "return_deadline": "2026-07-04"
        }
    )

    loan_id = create_response.json()["loan"]["id"]

    return_response = client.patch(
        f"/api/loans/{loan_id}",
        json={
            "return_date": "2026-06-25"
        }
    )

    assert return_response.status_code == 200

    assert (
        return_response.json()["loan"]["return_date"]
        == "2026-06-25"
    )

    book_response = client.get(
        f"/api/books/{book['id']}"
    )

    assert (
        book_response.json()["book"]["available_copies"]
        == 2
    )


def test_cannot_return_book_twice(client):
    prepare_library(client)

    create_response = client.post(
        "/api/loans",
        json=VALID_LOAN
    )

    loan_id = create_response.json()["loan"]["id"]

    first_return = client.patch(
        f"/api/loans/{loan_id}",
        json={
            "return_date": "2026-06-25"
        }
    )

    assert first_return.status_code == 200

    second_return = client.patch(
        f"/api/loans/{loan_id}",
        json={
            "return_date": "2026-06-26"
        }
    )

    assert second_return.status_code == 400

    assert second_return.json() == {
        "status": 400,
        "reason": "This book has already been returned"
    }


def test_delete_active_loan(client):
    book, reader = prepare_library(client)

    create_response = client.post(
        "/api/loans",
        json={
            "book_id": book["id"],
            "reader_id": reader["id"],
            "issue_date": "2026-05-30",
            "return_deadline": "2026-07-04"
        }
    )

    loan_id = create_response.json()["loan"]["id"]

    delete_response = client.delete(
        f"/api/loans/{loan_id}"
    )

    assert delete_response.status_code == 202

    book_response = client.get(
        f"/api/books/{book['id']}"
    )

    assert (
        book_response.json()["book"]["available_copies"]
        == 2
    )

    loan_response = client.get(
        f"/api/loans/{loan_id}"
    )

    assert loan_response.status_code == 404


def test_loan_deadline_before_issue_date(client):
    prepare_library(client)

    response = client.post(
        "/api/loans",
        json={
            "book_id": 1,
            "reader_id": 1,
            "issue_date": "2026-05-30",
            "return_deadline": "2026-05-20"
        }
    )

    assert response.status_code == 400

    assert (
        "return_deadline should be later than issue_date"
        in response.json()["reason"]
    )

