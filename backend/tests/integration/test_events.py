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
