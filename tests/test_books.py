from datetime import date


VALID_BOOK = {
    "title": "Мастер и Маргарита",
    "author": "Михаил Булгаков",
    "publication_year": 2006,
    "genre": "Роман",
    "total_copies": 5,
    "available_copies": 5
}


def test_create_book(client):
    response = client.post(
        "/api/books",
        json=VALID_BOOK
    )

    assert response.status_code == 200

    data = response.json()

    assert data["book"]["id"] == 1
    assert data["book"]["title"] == (
        "Мастер и Маргарита"
    )
    assert data["book"]["available_copies"] == 5


def test_get_books(client):
    client.post(
        "/api/books",
        json=VALID_BOOK
    )

    response = client.get(
        "/api/books"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["list"]) == 1
    assert data["list"][0]["author"] == (
        "Михаил Булгаков"
    )


def test_get_book_by_id(client):
    create_response = client.post(
        "/api/books",
        json=VALID_BOOK
    )

    book_id = create_response.json()["book"]["id"]

    response = client.get(
        f"/api/books/{book_id}"
    )

    assert response.status_code == 200
    assert response.json()["book"]["id"] == book_id


def test_get_missing_book(client):
    response = client.get(
        "/api/books/999"
    )

    assert response.status_code == 404
    assert response.json() == {
        "status": 404,
        "reason": "Book with id 999 was not found"
    }


def test_update_book(client):
    create_response = client.post(
        "/api/books",
        json=VALID_BOOK
    )

    book_id = create_response.json()["book"]["id"]

    response = client.patch(
        f"/api/books/{book_id}",
        json={
            "available_copies": 3
        }
    )

    assert response.status_code == 200
    assert (
        response.json()["book"]["available_copies"]
        == 3
    )

    assert (
        response.json()["book"]["title"]
        == "Мастер и Маргарита"
    )


def test_delete_book(client):
    create_response = client.post(
        "/api/books",
        json=VALID_BOOK
    )

    book_id = create_response.json()["book"]["id"]

    delete_response = client.delete(
        f"/api/books/{book_id}"
    )

    assert delete_response.status_code == 202

    get_response = client.get(
        f"/api/books/{book_id}"
    )

    assert get_response.status_code == 404


def test_create_book_without_title(client):
    invalid_book = VALID_BOOK.copy()
    invalid_book.pop("title")

    response = client.post(
        "/api/books",
        json=invalid_book
    )

    assert response.status_code == 400
    assert response.json() == {
        "status": 400,
        "reason": "Field 'title' is required"
    }


def test_create_book_with_future_year(client):
    invalid_book = VALID_BOOK.copy()

    invalid_book["publication_year"] = (
        date.today().year + 1
    )

    response = client.post(
        "/api/books",
        json=invalid_book
    )

    assert response.status_code == 400

    assert (
        "publication_year cannot be greater"
        in response.json()["reason"]
    )


def test_available_copies_exceed_total(client):
    invalid_book = VALID_BOOK.copy()

    invalid_book["total_copies"] = 2
    invalid_book["available_copies"] = 5

    response = client.post(
        "/api/books",
        json=invalid_book
    )

    assert response.status_code == 400

    assert (
        "available_copies cannot exceed "
        "total_copies"
        in response.json()["reason"]
    )