from datetime import UTC, datetime, timedelta

import jwt
import pytest


@pytest.mark.parametrize(
    "claims",
    [
        {"sub": "1", "exp": None},
        {"sub": "1", "exp": []},
        {"sub": "1", "iat": None},
        {"sub": "1", "iat": {}},
        {"sub": "invalid"},
        {"sub": "-1"},
        {"sub": "0"},
        {"sub": str(2**63)},
        {"sub": 1},
    ],
)
def test_invalid_jwt_claims_are_rejected(
    client,
    test_settings,
    claims,
):
    now = datetime.now(UTC)

    payload = {
        "sub": "1",
        "iat": now,
        "exp": now + timedelta(minutes=30),
    }

    payload.update(claims)

    token = jwt.encode(
        payload,
        test_settings.jwt_secret_key.get_secret_value(),
        algorithm="HS256",
    )

    response = client.get(
        "/api/events",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    "event_id",
    [0, -1, 2**63],
)
def test_invalid_event_id_for_booking(
    client,
    customer_headers,
    event_id,
):
    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 1},
        headers=customer_headers,
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "event_id",
    [0, -1, 2**63],
)
def test_invalid_event_id_for_inventory(
    client,
    admin_headers,
    event_id,
):
    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 1},
        headers=admin_headers,
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "event_id",
    [0, -1, 2**63],
)
def test_invalid_event_id_for_deletion(
    client,
    admin_headers,
    event_id,
):
    response = client.delete(
        f"/api/events/{event_id}",
        headers=admin_headers,
    )

    assert response.status_code == 422


@pytest.mark.parametrize(
    "booking_id",
    [0, -1, 2**63],
)
def test_invalid_booking_id_for_cancellation(
    client,
    customer_headers,
    booking_id,
):
    response = client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=customer_headers,
    )

    assert response.status_code == 422


def test_inventory_overflow_is_rejected(
    client,
    admin_headers,
):
    payload = {
        "event_code": "OVERFLOW001",
        "name": "Inventory Boundary Test",
        "venue": "Coimbatore",
        "category": "Technology",
        "event_datetime": (datetime.now(UTC) + timedelta(days=30)).isoformat(),
        "ticket_price": 10000,
        "available_seats": 2**63 - 1,
    }

    response = client.post(
        "/api/events",
        json=payload,
        headers=admin_headers,
    )

    assert response.status_code == 201

    event_id = response.json()["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 1},
        headers=admin_headers,
    )

    assert response.status_code == 409

    response = client.get(
        "/api/events",
        headers=admin_headers,
    )

    assert response.status_code == 200

    event = next(event for event in response.json() if event["id"] == event_id)

    assert event["available_seats"] == 2**63 - 1


@pytest.mark.parametrize(
    "event_id",
    [0, -1, 2**63],
)
def test_invalid_event_id_for_update(
    client,
    admin_headers,
    event_id,
):
    payload = {
        "event_code": "UPDATE001",
        "name": "Updated Event",
        "venue": "Coimbatore",
        "category": "Technology",
        "event_datetime": (datetime.now(UTC) + timedelta(days=30)).isoformat(),
        "ticket_price": 49900,
        "available_seats": 100,
    }

    response = client.put(
        f"/api/events/{event_id}",
        json=payload,
        headers=admin_headers,
    )

    assert response.status_code == 422
