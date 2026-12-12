from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import select

from app.models.event import Event


@pytest.fixture
def inventory_event(client, admin_headers):
    payload = {
        "event_code": "INV001",
        "name": "Developer Conference",
        "venue": "Coimbatore",
        "category": "Technology",
        "event_datetime": (datetime.now(UTC) + timedelta(days=30)).isoformat(),
        "ticket_price": 49900,
        "available_seats": 200,
    }

    response = client.post(
        "/api/events",
        json=payload,
        headers=admin_headers,
    )

    assert response.status_code == 201

    return response.json()


def test_admin_can_add_seats(
    client,
    admin_headers,
    inventory_event,
):
    event_id = inventory_event["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 50},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["available_seats"] == 250
    assert response.json()["id"] == event_id


def test_added_seats_are_persisted(
    client,
    admin_headers,
    inventory_event,
    test_session_factory,
):
    event_id = inventory_event["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 100},
        headers=admin_headers,
    )

    assert response.status_code == 200

    with test_session_factory() as session:
        event = session.scalar(select(Event).where(Event.id == event_id))

        assert event.available_seats == 300


def test_customer_cannot_add_seats(
    client,
    customer_headers,
    inventory_event,
):
    event_id = inventory_event["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 50},
        headers=customer_headers,
    )

    assert response.status_code == 403


def test_add_seats_requires_authentication(
    client,
    inventory_event,
):
    event_id = inventory_event["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 50},
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    "payload",
    [
        {"seats": 0},
        {"seats": -10},
        {"seats": 2.5},
        {"seats": "50"},
        {"seats": True},
        {"seats": None},
        {},
    ],
)
def test_invalid_seats_do_not_change_inventory(
    client,
    admin_headers,
    inventory_event,
    test_session_factory,
    payload,
):
    event_id = inventory_event["id"]

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json=payload,
        headers=admin_headers,
    )

    assert response.status_code == 422

    with test_session_factory() as session:
        event = session.get(Event, event_id)

        assert event.available_seats == 200


def test_add_seats_to_nonexistent_event(
    client,
    admin_headers,
):
    response = client.post(
        "/api/events/999999/add-seats",
        json={"seats": 50},
        headers=admin_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_cannot_add_seats_to_deleted_event(
    client,
    admin_headers,
    inventory_event,
):
    event_id = inventory_event["id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers=admin_headers,
    )

    assert response.status_code == 204

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 50},
        headers=admin_headers,
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Event not found"


def test_multiple_seat_additions(
    client,
    admin_headers,
    inventory_event,
):
    event_id = inventory_event["id"]

    for seats in [50, 25, 10]:
        response = client.post(
            f"/api/events/{event_id}/add-seats",
            json={"seats": seats},
            headers=admin_headers,
        )

        assert response.status_code == 200

    assert response.json()["available_seats"] == 285


def test_can_restock_sold_out_event(
    client,
    admin_headers,
    inventory_event,
):
    event_id = inventory_event["id"]

    payload = {key: value for key, value in inventory_event.items() if key != "id"}

    payload["available_seats"] = 0

    response = client.put(
        f"/api/events/{event_id}",
        json=payload,
        headers=admin_headers,
    )

    assert response.status_code == 200

    response = client.post(
        f"/api/events/{event_id}/add-seats",
        json={"seats": 50},
        headers=admin_headers,
    )

    assert response.status_code == 200
    assert response.json()["available_seats"] == 50
