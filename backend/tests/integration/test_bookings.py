from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import text

from app.models.event import Event


@pytest.fixture
def booking_event(client, admin_headers):
    payload = {
        "event_code": "BOOK001",
        "name": "Future Tech Summit",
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


def test_customer_can_book_tickets(
    client,
    customer_headers,
    booking_event,
):
    event_id = booking_event["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=customer_headers,
    )

    assert response.status_code == 201

    booking = response.json()

    assert isinstance(booking["id"], int)
    assert isinstance(booking["user_id"], int)
    assert booking["event_id"] == event_id
    assert booking["ticket_count"] == 2
    assert booking["total_price"] == 99800
    assert booking["status"] == "confirmed"

    booked_at = datetime.fromisoformat(booking["booked_at"])

    assert booked_at.tzinfo is not None
    assert booked_at <= datetime.now(UTC)


def test_booking_decreases_available_seats(
    client,
    customer_headers,
    booking_event,
    test_session_factory,
):
    event_id = booking_event["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=customer_headers,
    )

    assert response.status_code == 201

    with test_session_factory() as session:
        event = session.get(Event, event_id)

        assert event.available_seats == 8


def test_booking_all_available_seats(
    client,
    customer_headers,
    booking_event,
    test_session_factory,
):
    event_id = booking_event["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 10},
        headers=customer_headers,
    )

    assert response.status_code == 201

    with test_session_factory() as session:
        event = session.get(Event, event_id)

        assert event.available_seats == 0


def test_cannot_book_more_than_available(
    client,
    customer_headers,
    booking_event,
    test_session_factory,
):
    event_id = booking_event["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 11},
        headers=customer_headers,
    )

    assert response.status_code == 409

    with test_session_factory() as session:
        event = session.get(Event, event_id)

        assert event.available_seats == 10


@pytest.mark.parametrize(
    "payload",
    [
        {"tickets": 0},
        {"tickets": -1},
        {"tickets": 2.5},
        {"tickets": "2"},
        {"tickets": True},
        {"tickets": None},
        {},
    ],
)
def test_invalid_ticket_quantity(
    client,
    customer_headers,
    booking_event,
    test_session_factory,
    payload,
):
    event_id = booking_event["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json=payload,
        headers=customer_headers,
    )

    assert response.status_code == 422

    with test_session_factory() as session:
        event = session.get(Event, event_id)

        assert event.available_seats == 10


def test_cannot_book_sold_out_event(
    client,
    customer_headers,
    booking_event,
):
    event_id = booking_event["id"]

    first = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 10},
        headers=customer_headers,
    )

    assert first.status_code == 201

    second = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 1},
        headers=customer_headers,
    )

    assert second.status_code == 409


def test_cannot_book_past_event(
    client,
    admin_headers,
    customer_headers,
    booking_event,
    test_session_factory,
):
    event_id = booking_event["id"]

    payload = {key: value for key, value in booking_event.items() if key != "id"}

    payload["event_datetime"] = (datetime.now(UTC) - timedelta(days=1)).isoformat()

    response = client.put(
        f"/api/events/{event_id}",
        json=payload,
        headers=admin_headers,
    )

    assert response.status_code == 200

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=customer_headers,
    )

    assert response.status_code == 409

    with test_session_factory() as session:
        event = session.get(Event, event_id)

        assert event.available_seats == 10


def test_cannot_book_nonexistent_event(
    client,
    customer_headers,
):
    response = client.post(
        "/api/events/999999/book",
        json={"tickets": 2},
        headers=customer_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_cannot_book_deleted_event(
    client,
    admin_headers,
    customer_headers,
    booking_event,
):
    event_id = booking_event["id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers=admin_headers,
    )

    assert response.status_code == 204

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=customer_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_booking_requires_authentication(
    client,
    booking_event,
):
    event_id = booking_event["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
    )

    assert response.status_code == 401


def test_booking_record_is_persisted(
    client,
    customer_headers,
    booking_event,
    test_session_factory,
):
    event_id = booking_event["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 3},
        headers=customer_headers,
    )

    assert response.status_code == 201

    booking = response.json()

    with test_session_factory() as session:
        record = (
            session.execute(
                text("SELECT * FROM bookings WHERE id = :booking_id"),
                {"booking_id": booking["id"]},
            )
            .mappings()
            .one()
        )

        user_id = session.execute(
            text("SELECT id FROM users WHERE email = :email"),
            {"email": "customer@example.com"},
        ).scalar_one()

        assert record["user_id"] == user_id
        assert record["event_id"] == event_id
        assert record["ticket_count"] == 3
        assert record["total_price"] == 149700
        assert record["status"] == "confirmed"
        assert record["booked_at"] is not None


def test_booking_price_snapshot(
    client,
    admin_headers,
    customer_headers,
    booking_event,
    test_session_factory,
):
    event_id = booking_event["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 2},
        headers=customer_headers,
    )

    assert response.status_code == 201

    booking_id = response.json()["id"]

    payload = {key: value for key, value in booking_event.items() if key != "id"}

    payload["ticket_price"] = 59900
    payload["available_seats"] = 8

    response = client.put(
        f"/api/events/{event_id}",
        json=payload,
        headers=admin_headers,
    )

    assert response.status_code == 200

    with test_session_factory() as session:
        total_price = session.execute(
            text("SELECT total_price FROM bookings WHERE id = :booking_id"),
            {"booking_id": booking_id},
        ).scalar_one()

        assert total_price == 99800


def test_multiple_bookings_reduce_inventory(
    client,
    customer_headers,
    booking_event,
    test_session_factory,
):
    event_id = booking_event["id"]

    for quantity in [2, 3, 4]:
        response = client.post(
            f"/api/events/{event_id}/book",
            json={"tickets": quantity},
            headers=customer_headers,
        )

        assert response.status_code == 201

    with test_session_factory() as session:
        event = session.get(Event, event_id)

        assert event.available_seats == 1


def test_rejected_booking_creates_no_record(
    client,
    customer_headers,
    booking_event,
    test_session_factory,
):
    event_id = booking_event["id"]

    response = client.post(
        f"/api/events/{event_id}/book",
        json={"tickets": 11},
        headers=customer_headers,
    )

    assert response.status_code == 409

    with test_session_factory() as session:
        count = session.execute(
            text("SELECT COUNT(*) FROM bookings WHERE event_id = :event_id"),
            {"event_id": event_id},
        ).scalar_one()

        assert count == 0
