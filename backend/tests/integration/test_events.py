from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import text


@pytest.fixture
def event_payload():
    return {
        "event_code": "EVT001",
        "name": "Future Tech Summit",
        "venue": "Coimbatore Convention Centre",
        "category": "Technology",
        "event_datetime": (datetime.now(UTC) + timedelta(days=30)).isoformat(),
        "ticket_price": 49900,
        "available_seats": 200,
    }


def test_admin_can_create_event(client, admin_headers, event_payload):
    response = client.post(
        "/api/events",
        json=event_payload,
        headers=admin_headers,
    )

    assert response.status_code == 201

    data = response.json()

    assert isinstance(data["id"], int)

    for field in (
        "event_code",
        "name",
        "venue",
        "category",
        "ticket_price",
        "available_seats",
    ):
        assert data[field] == event_payload[field]

    assert datetime.fromisoformat(data["event_datetime"]) == datetime.fromisoformat(
        event_payload["event_datetime"]
    )


def test_customer_cannot_create_event(client, customer_headers, event_payload):
    response = client.post(
        "/api/events",
        json=event_payload,
        headers=customer_headers,
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_create_event(client, event_payload):
    response = client.post(
        "/api/events",
        json=event_payload,
    )

    assert response.status_code == 401


def test_duplicate_event_code_is_rejected(client, admin_headers, event_payload):
    first_response = client.post(
        "/api/events",
        json=event_payload,
        headers=admin_headers,
    )

    assert first_response.status_code == 201

    second_response = client.post(
        "/api/events",
        json=event_payload,
        headers=admin_headers,
    )

    assert second_response.status_code == 409


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("ticket_price", -100),
        ("available_seats", -1),
        ("name", ""),
        ("event_code", ""),
        ("venue", ""),
        ("category", ""),
        ("available_seats", 2.5),
        ("ticket_price", 499.5),
    ],
)
def test_create_event_rejects_invalid_input(
    client,
    admin_headers,
    event_payload,
    field,
    value,
):
    event_payload[field] = value

    response = client.post(
        "/api/events",
        json=event_payload,
        headers=admin_headers,
    )

    assert response.status_code == 422


def test_created_event_is_persisted(
    client,
    admin_headers,
    event_payload,
    test_session_factory,
):
    response = client.post(
        "/api/events",
        json=event_payload,
        headers=admin_headers,
    )

    assert response.status_code == 201

    event_id = response.json()["id"]

    with test_session_factory() as session:
        event = (
            session.execute(
                text(
                    "SELECT event_code, ticket_price, "
                    "available_seats FROM events "
                    "WHERE id = :event_id"
                ),
                {"event_id": event_id},
            )
            .mappings()
            .one()
        )

        assert event["event_code"] == "EVT001"
        assert event["ticket_price"] == 49900
        assert event["available_seats"] == 200


@pytest.fixture
def created_event(client, admin_headers, event_payload):
    response = client.post(
        "/api/events",
        json=event_payload,
        headers=admin_headers,
    )

    assert response.status_code == 201

    return response.json()


# UPCOMING EVENT LISTING


def test_list_upcoming_events(client, customer_headers, created_event):
    response = client.get(
        "/api/events",
        headers=customer_headers,
    )

    assert response.status_code == 200

    events = response.json()

    assert len(events) == 1
    assert events[0]["id"] == created_event["id"]


def test_list_events_requires_authentication(client):
    response = client.get("/api/events")

    assert response.status_code == 401


def test_list_events_returns_empty_list(client, customer_headers):
    response = client.get(
        "/api/events",
        headers=customer_headers,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_past_events_are_excluded(
    client, admin_headers, customer_headers, event_payload
):
    event_payload["event_datetime"] = (
        datetime.now(UTC) - timedelta(days=1)
    ).isoformat()

    response = client.post(
        "/api/events",
        json=event_payload,
        headers=admin_headers,
    )

    assert response.status_code == 201

    response = client.get(
        "/api/events",
        headers=customer_headers,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_sold_out_events_are_included(
    client, admin_headers, customer_headers, event_payload
):
    event_payload["available_seats"] = 0

    response = client.post(
        "/api/events",
        json=event_payload,
        headers=admin_headers,
    )

    assert response.status_code == 201

    response = client.get(
        "/api/events",
        headers=customer_headers,
    )

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["available_seats"] == 0


# EVENT UPDATE


def test_admin_can_update_event(client, admin_headers, event_payload, created_event):
    event_id = created_event["id"]

    event_payload["name"] = "Updated Tech Summit"
    event_payload["ticket_price"] = 59900

    response = client.put(
        f"/api/events/{event_id}",
        json=event_payload,
        headers=admin_headers,
    )

    assert response.status_code == 200

    data = response.json()

    assert data["id"] == event_id
    assert data["name"] == "Updated Tech Summit"
    assert data["ticket_price"] == 59900


def test_customer_cannot_update_event(
    client, customer_headers, event_payload, created_event
):
    event_id = created_event["id"]

    response = client.put(
        f"/api/events/{event_id}",
        json=event_payload,
        headers=customer_headers,
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_update_event(client, event_payload, created_event):
    event_id = created_event["id"]

    response = client.put(
        f"/api/events/{event_id}",
        json=event_payload,
    )

    assert response.status_code == 401


def test_update_nonexistent_event(client, admin_headers, event_payload):
    response = client.put(
        "/api/events/999999",
        json=event_payload,
        headers=admin_headers,
    )

    assert response.status_code == 404


def test_update_rejects_duplicate_event_code(
    client, admin_headers, event_payload, created_event
):
    event_payload["event_code"] = "EVT002"

    response = client.post(
        "/api/events",
        json=event_payload,
        headers=admin_headers,
    )

    assert response.status_code == 201

    second_event_id = response.json()["id"]

    event_payload["event_code"] = created_event["event_code"]

    response = client.put(
        f"/api/events/{second_event_id}",
        json=event_payload,
        headers=admin_headers,
    )

    assert response.status_code == 409


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("ticket_price", -100),
        ("available_seats", -1),
        ("name", "   "),
    ],
)
def test_update_rejects_invalid_data(
    client,
    admin_headers,
    event_payload,
    created_event,
    field,
    value,
):
    event_id = created_event["id"]
    event_payload[field] = value

    response = client.put(
        f"/api/events/{event_id}",
        json=event_payload,
        headers=admin_headers,
    )

    assert response.status_code == 422


# EVENT DELETION


def test_admin_can_delete_event(client, admin_headers, customer_headers, created_event):
    event_id = created_event["id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers=admin_headers,
    )

    assert response.status_code == 204

    response = client.get(
        "/api/events",
        headers=customer_headers,
    )

    assert response.status_code == 200
    assert response.json() == []


def test_customer_cannot_delete_event(client, customer_headers, created_event):
    event_id = created_event["id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers=customer_headers,
    )

    assert response.status_code == 403


def test_unauthenticated_user_cannot_delete_event(client, created_event):
    event_id = created_event["id"]

    response = client.delete(f"/api/events/{event_id}")

    assert response.status_code == 401


def test_delete_nonexistent_event(client, admin_headers):
    response = client.delete(
        "/api/events/999999",
        headers=admin_headers,
    )

    assert response.status_code == 404


def test_event_cannot_be_deleted_twice(client, admin_headers, created_event):
    event_id = created_event["id"]

    first = client.delete(
        f"/api/events/{event_id}",
        headers=admin_headers,
    )

    assert first.status_code == 204

    second = client.delete(
        f"/api/events/{event_id}",
        headers=admin_headers,
    )

    assert second.status_code == 404


def test_deleted_event_record_is_preserved(
    client,
    admin_headers,
    created_event,
    test_session_factory,
):
    event_id = created_event["id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers=admin_headers,
    )

    assert response.status_code == 204

    with test_session_factory() as session:
        event = (
            session.execute(
                text("SELECT is_deleted FROM events WHERE id = :event_id"),
                {"event_id": event_id},
            )
            .mappings()
            .one()
        )

        assert bool(event["is_deleted"]) is True


def test_deleted_event_cannot_be_updated(
    client, admin_headers, event_payload, created_event
):
    event_id = created_event["id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers=admin_headers,
    )

    assert response.status_code == 204

    response = client.put(
        f"/api/events/{event_id}",
        json=event_payload,
        headers=admin_headers,
    )

    assert response.status_code == 404
