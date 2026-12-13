from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import update

from app.models.booking import Booking


@pytest.fixture
def history_event(client, admin_headers):
    payload = {
        "event_code": "HISTORY001",
        "name": "Future Tech Summit",
        "venue": "Coimbatore",
        "category": "Technology",
        "event_datetime": (datetime.now(UTC) + timedelta(days=30)).isoformat(),
        "ticket_price": 49900,
        "available_seats": 100,
    }

    response = client.post(
        "/api/events",
        json=payload,
        headers=admin_headers,
    )

    assert response.status_code == 201
    return response.json()


@pytest.fixture
def second_customer_headers(client):
    payload = {
        "name": "Second Customer",
        "email": "second@example.com",
        "password": "SecurePass123",
    }

    response = client.post(
        "/api/auth/register",
        json=payload,
    )

    assert response.status_code == 201

    response = client.post(
        "/api/auth/login",
        json={
            "email": payload["email"],
            "password": payload["password"],
        },
    )

    assert response.status_code == 200

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}


def create_booking(client, headers, event_id, tickets=2):
    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": tickets},
        headers=headers,
    )

    assert response.status_code == 201
    return response.json()


def test_my_bookings_requires_authentication(client):
    response = client.get("/api/bookings/me")

    assert response.status_code == 401


def test_my_bookings_returns_empty_list(client, customer_headers):
    response = client.get(
        "/api/bookings/me",
        headers=customer_headers,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_user_can_view_own_booking(client, customer_headers, history_event):
    booking = create_booking(client, customer_headers, history_event["id"])

    response = client.get(
        "/api/bookings/me",
        headers=customer_headers,
    )

    assert response.status_code == 200

    records = response.json()

    assert len(records) == 1
    assert records[0]["id"] == booking["id"]
    assert records[0]["ticket_count"] == 2
    assert records[0]["total_price"] == 99800
    assert records[0]["status"] == "confirmed"


def test_users_cannot_view_other_users_bookings(
    client,
    customer_headers,
    second_customer_headers,
    history_event,
):
    first = create_booking(client, customer_headers, history_event["id"])

    second = create_booking(client, second_customer_headers, history_event["id"])

    response = client.get(
        "/api/bookings/me",
        headers=customer_headers,
    )

    assert response.status_code == 200

    ids = [booking["id"] for booking in response.json()]

    assert ids == [first["id"]]
    assert second["id"] not in ids


def test_booking_history_contains_event_details(
    client, customer_headers, history_event
):
    create_booking(client, customer_headers, history_event["id"])

    response = client.get(
        "/api/bookings/me",
        headers=customer_headers,
    )

    assert response.status_code == 200

    event = response.json()[0]["event"]

    assert event["id"] == history_event["id"]
    assert event["event_code"] == "HISTORY001"
    assert event["name"] == "Future Tech Summit"
    assert event["venue"] == "Coimbatore"
    assert event["category"] == "Technology"
    assert event["ticket_price"] == 49900
    assert event["available_seats"] == 98
    assert event["event_datetime"] is not None


def test_bookings_are_ordered_newest_first(client, customer_headers, history_event):
    first = create_booking(client, customer_headers, history_event["id"], 1)

    second = create_booking(client, customer_headers, history_event["id"], 2)

    third = create_booking(client, customer_headers, history_event["id"], 3)

    response = client.get(
        "/api/bookings/me",
        headers=customer_headers,
    )

    assert response.status_code == 200

    ids = [booking["id"] for booking in response.json()]

    assert ids == [third["id"], second["id"], first["id"]]


def test_booking_history_preserves_original_price(
    client, admin_headers, customer_headers, history_event
):
    create_booking(client, customer_headers, history_event["id"])

    payload = {key: value for key, value in history_event.items() if key != "id"}

    payload["ticket_price"] = 59900
    payload["available_seats"] = 98

    response = client.put(
        f"/api/events/{history_event['id']}",
        json=payload,
        headers=admin_headers,
    )

    assert response.status_code == 200

    response = client.get(
        "/api/bookings/me",
        headers=customer_headers,
    )

    assert response.status_code == 200

    booking = response.json()[0]

    assert booking["total_price"] == 99800
    assert booking["event"]["ticket_price"] == 59900


def test_booking_history_includes_cancelled_bookings(
    client,
    customer_headers,
    history_event,
    test_session_factory,
):
    booking = create_booking(client, customer_headers, history_event["id"])

    with test_session_factory() as session:
        session.execute(
            update(Booking)
            .where(Booking.id == booking["id"])
            .values(status="cancelled")
        )

        session.commit()

    response = client.get(
        "/api/bookings/me",
        headers=customer_headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["status"] == "cancelled"


def test_booking_history_survives_event_deletion(
    client, admin_headers, customer_headers, history_event
):
    booking = create_booking(client, customer_headers, history_event["id"])

    response = client.delete(
        f"/api/events/{history_event['id']}",
        headers=admin_headers,
    )

    assert response.status_code == 204

    response = client.get(
        "/api/bookings/me",
        headers=customer_headers,
    )

    assert response.status_code == 200

    records = response.json()

    assert len(records) == 1
    assert records[0]["id"] == booking["id"]
    assert records[0]["event"]["name"] == "Future Tech Summit"


def test_admin_cannot_view_customer_booking_history(
    client, admin_headers, customer_headers, history_event
):
    create_booking(client, customer_headers, history_event["id"])

    response = client.get(
        "/api/bookings/me",
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json() == []
