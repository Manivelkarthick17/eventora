from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import update

from app.models.event import Event


@pytest.fixture
def cancellation_event(client, admin_headers):
    payload = {
        "event_code": "CANCEL001",
        "name": "Eventora Tech Conference",
        "venue": "Coimbatore",
        "category": "Technology",
        "event_datetime": (datetime.now(UTC) + timedelta(days=30)).isoformat(),
        "ticket_price": 49900,
        "available_seats": 10,
    }

    response = client.post(
        "/api/events",
        json=payload,
        headers=admin_headers,
    )

    assert response.status_code == 201
    return response.json()


@pytest.fixture
def another_customer_headers(client):
    payload = {
        "name": "Another Customer",
        "email": "another@example.com",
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

    return {"Authorization": (f"Bearer {response.json()['access_token']}")}


def create_booking(client, headers, event_id, tickets=2):
    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": tickets},
        headers=headers,
    )

    assert response.status_code == 201
    return response.json()


@pytest.fixture
def confirmed_booking(client, customer_headers, cancellation_event):
    return create_booking(
        client,
        customer_headers,
        cancellation_event["id"],
    )


def get_available_seats(session_factory, event_id):
    with session_factory() as session:
        event = session.get(Event, event_id)
        return event.available_seats


def cancel_booking(client, headers, booking_id):
    return client.post(
        f"/api/bookings/{booking_id}/cancel",
        headers=headers,
    )


def test_customer_can_cancel_own_booking(client, customer_headers, confirmed_booking):
    response = cancel_booking(
        client,
        customer_headers,
        confirmed_booking["id"],
    )

    assert response.status_code == 200
    assert response.json()["id"] == confirmed_booking["id"]
    assert response.json()["status"] == "cancelled"


def test_cancellation_restores_reserved_seats(
    client,
    customer_headers,
    confirmed_booking,
    cancellation_event,
    test_session_factory,
):
    event_id = cancellation_event["id"]

    assert get_available_seats(test_session_factory, event_id) == 8

    response = cancel_booking(
        client,
        customer_headers,
        confirmed_booking["id"],
    )

    assert response.status_code == 200

    assert get_available_seats(test_session_factory, event_id) == 10


def test_booking_cannot_be_cancelled_twice(
    client,
    customer_headers,
    confirmed_booking,
    cancellation_event,
    test_session_factory,
):
    first = cancel_booking(
        client,
        customer_headers,
        confirmed_booking["id"],
    )

    assert first.status_code == 200

    second = cancel_booking(
        client,
        customer_headers,
        confirmed_booking["id"],
    )

    assert second.status_code == 409

    assert (
        get_available_seats(
            test_session_factory,
            cancellation_event["id"],
        )
        == 10
    )


def test_customer_cannot_cancel_another_users_booking(
    client,
    another_customer_headers,
    confirmed_booking,
    cancellation_event,
    test_session_factory,
):
    response = cancel_booking(
        client,
        another_customer_headers,
        confirmed_booking["id"],
    )

    assert response.status_code == 403

    assert (
        get_available_seats(
            test_session_factory,
            cancellation_event["id"],
        )
        == 8
    )


def test_admin_cannot_cancel_customer_booking(
    client,
    admin_headers,
    confirmed_booking,
    cancellation_event,
    test_session_factory,
):
    response = cancel_booking(
        client,
        admin_headers,
        confirmed_booking["id"],
    )

    assert response.status_code == 403

    assert (
        get_available_seats(
            test_session_factory,
            cancellation_event["id"],
        )
        == 8
    )


def test_cancellation_requires_authentication(client, confirmed_booking):
    response = client.post(f"/api/bookings/{confirmed_booking['id']}/cancel")

    assert response.status_code == 401


def test_cancellation_of_nonexistent_booking(client, customer_headers):
    response = cancel_booking(
        client,
        customer_headers,
        999999,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Booking not found"


def test_cannot_cancel_after_event_starts(
    client,
    customer_headers,
    confirmed_booking,
    cancellation_event,
    test_session_factory,
):
    with test_session_factory() as session:
        session.execute(
            update(Event)
            .where(Event.id == cancellation_event["id"])
            .values(event_datetime=(datetime.now(UTC) - timedelta(hours=1)))
        )
        session.commit()

    response = cancel_booking(
        client,
        customer_headers,
        confirmed_booking["id"],
    )

    assert response.status_code == 409

    assert (
        get_available_seats(
            test_session_factory,
            cancellation_event["id"],
        )
        == 8
    )


def test_cancelled_booking_remains_in_history(
    client, customer_headers, confirmed_booking
):
    response = cancel_booking(
        client,
        customer_headers,
        confirmed_booking["id"],
    )

    assert response.status_code == 200

    response = client.get(
        "/api/bookings/me",
        headers=customer_headers,
    )

    assert response.status_code == 200

    bookings = response.json()

    assert len(bookings) == 1
    assert bookings[0]["id"] == confirmed_booking["id"]
    assert bookings[0]["status"] == "cancelled"


def test_cancellation_preserves_original_booking_price(
    client, customer_headers, confirmed_booking
):
    response = cancel_booking(
        client,
        customer_headers,
        confirmed_booking["id"],
    )

    assert response.status_code == 200

    booking = response.json()

    assert booking["total_price"] == 99800
    assert booking["ticket_count"] == 2
    assert booking["booked_at"] == confirmed_booking["booked_at"]


def test_future_deleted_event_booking_can_be_cancelled(
    client,
    admin_headers,
    customer_headers,
    confirmed_booking,
    cancellation_event,
    test_session_factory,
):
    response = client.delete(
        f"/api/events/{cancellation_event['id']}",
        headers=admin_headers,
    )

    assert response.status_code == 204

    response = cancel_booking(
        client,
        customer_headers,
        confirmed_booking["id"],
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

    assert (
        get_available_seats(
            test_session_factory,
            cancellation_event["id"],
        )
        == 10
    )


def test_cancellation_restores_only_selected_booking_seats(
    client,
    customer_headers,
    cancellation_event,
    test_session_factory,
):
    event_id = cancellation_event["id"]

    first = create_booking(client, customer_headers, event_id, 2)

    second = create_booking(client, customer_headers, event_id, 3)

    assert get_available_seats(test_session_factory, event_id) == 5

    response = cancel_booking(
        client,
        customer_headers,
        first["id"],
    )

    assert response.status_code == 200

    assert get_available_seats(test_session_factory, event_id) == 7

    response = client.get(
        "/api/bookings/me",
        headers=customer_headers,
    )

    assert response.status_code == 200

    statuses = {booking["id"]: booking["status"] for booking in response.json()}

    assert statuses[first["id"]] == "cancelled"
    assert statuses[second["id"]] == "confirmed"
