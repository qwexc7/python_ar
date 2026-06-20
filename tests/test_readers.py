VALID_READER = {
    "full_name": "Прудий Ярослав Романович",
    "email": "prudiy@example.com",
    "phone": "+79991234567",
    "registration_date": "2026-06-01"
}


def test_create_reader(client):
    response = client.post(
        "/api/readers",
        json=VALID_READER
    )

    assert response.status_code == 200

    data = response.json()

    assert data["reader"]["id"] == 1
    assert data["reader"]["full_name"] == (
        "Прудий Ярослав Романович"
    )
    assert data["reader"]["email"] == (
        "prudiy@example.com"
    )


def test_get_readers(client):
    client.post(
        "/api/readers",
        json=VALID_READER
    )

    response = client.get(
        "/api/readers"
    )

    assert response.status_code == 200

    data = response.json()

    assert len(data["list"]) == 1
    assert data["list"][0]["email"] == (
        "prudiy@example.com"
    )


def test_get_reader_by_id(client):
    create_response = client.post(
        "/api/readers",
        json=VALID_READER
    )

    reader_id = (
        create_response.json()["reader"]["id"]
    )

    response = client.get(
        f"/api/readers/{reader_id}"
    )

    assert response.status_code == 200
    assert (
        response.json()["reader"]["id"]
        == reader_id
    )


def test_get_missing_reader(client):
    response = client.get(
        "/api/readers/999"
    )

    assert response.status_code == 404

    assert response.json() == {
        "status": 404,
        "reason": "Reader with id 999 was not found"
    }


def test_update_reader(client):
    create_response = client.post(
        "/api/readers",
        json=VALID_READER
    )

    reader_id = (
        create_response.json()["reader"]["id"]
    )

    response = client.patch(
        f"/api/readers/{reader_id}",
        json={
            "phone": "+78881234567"
        }
    )

    assert response.status_code == 200
    assert (
        response.json()["reader"]["phone"]
        == "+78881234567"
    )

    assert (
        response.json()["reader"]["full_name"]
        == "Прудий Ярослав Романович"
    )


def test_delete_reader(client):
    create_response = client.post(
        "/api/readers",
        json=VALID_READER
    )

    reader_id = (
        create_response.json()["reader"]["id"]
    )

    delete_response = client.delete(
        f"/api/readers/{reader_id}"
    )

    assert delete_response.status_code == 202

    get_response = client.get(
        f"/api/readers/{reader_id}"
    )

    assert get_response.status_code == 404


def test_create_reader_without_name(client):
    invalid_reader = VALID_READER.copy()
    invalid_reader.pop("full_name")

    response = client.post(
        "/api/readers",
        json=invalid_reader
    )

    assert response.status_code == 400

    assert response.json() == {
        "status": 400,
        "reason": "Field 'full_name' is required"
    }


def test_create_reader_with_invalid_email(client):
    invalid_reader = VALID_READER.copy()
    invalid_reader["email"] = "incorrect-email"

    response = client.post(
        "/api/readers",
        json=invalid_reader
    )

    assert response.status_code == 400
    assert "email" in response.json()["reason"]


def test_duplicate_reader_email(client):
    first_response = client.post(
        "/api/readers",
        json=VALID_READER
    )

    assert first_response.status_code == 200

    second_reader = VALID_READER.copy()
    second_reader["full_name"] = (
        "Петров Пётр Петрович"
    )

    second_response = client.post(
        "/api/readers",
        json=second_reader
    )

    assert second_response.status_code == 400

    assert second_response.json() == {
        "status": 400,
        "reason": "Reader with this email already exists"
    }