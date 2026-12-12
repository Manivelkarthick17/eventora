from datetime import UTC, datetime, timedelta

import pytest


@pytest.fixture
def search_events(client, admin_headers):
    now = datetime.now(UTC)

    events = [
        {
            "event_code": "SEARCH001",
            "name": "Future Tech Summit",
            "venue": "Coimbatore",
            "category": "Technology",
            "event_datetime": (now + timedelta(days=10)).isoformat(),
            "ticket_price": 49900,
            "available_seats": 100,
        },
        {
            "event_code": "SEARCH002",
            "name": "Music Festival",
            "venue": "Chennai",
            "category": "Music",
            "event_datetime": (now + timedelta(days=20)).isoformat(),
            "ticket_price": 99900,
            "available_seats": 200,
        },
        {
            "event_code": "SEARCH003",
            "name": "Tech Innovation Expo",
            "venue": "Chennai",
            "category": "Technology",
            "event_datetime": (now + timedelta(days=30)).isoformat(),
            "ticket_price": 29900,
            "available_seats": 50,
        },
        {
            "event_code": "SEARCH004",
            "name": "Past Tech Conference",
            "venue": "Coimbatore",
            "category": "Technology",
            "event_datetime": (now - timedelta(days=10)).isoformat(),
            "ticket_price": 19900,
            "available_seats": 50,
        },
    ]

    created = []

    for event in events:
        response = client.post(
            "/api/events",
            json=event,
            headers=admin_headers,
        )

        assert response.status_code == 201

        created.append(response.json())

    return created


@pytest.mark.parametrize(
    ("params", "expected_codes"),
    [
        (
            {"name": "tech"},
            ["SEARCH001", "SEARCH003"],
        ),
        (
            {"venue": "chennai"},
            ["SEARCH002", "SEARCH003"],
        ),
        (
            {"category": "technology"},
            ["SEARCH001", "SEARCH003"],
        ),
        (
            {"min_price": 50000},
            ["SEARCH002"],
        ),
        (
            {"max_price": 30000},
            ["SEARCH003"],
        ),
        (
            {
                "min_price": 29900,
                "max_price": 49900,
            },
            ["SEARCH001", "SEARCH003"],
        ),
        (
            {
                "category": "Technology",
                "venue": "Chennai",
                "max_price": 50000,
            },
            ["SEARCH003"],
        ),
        (
            {"name": "Nonexistent Event"},
            [],
        ),
        (
            {},
            ["SEARCH001", "SEARCH002", "SEARCH003"],
        ),
    ],
)
def test_search_events(
    client,
    customer_headers,
    search_events,
    params,
    expected_codes,
):
    response = client.get(
        "/api/events/search",
        params=params,
        headers=customer_headers,
    )

    assert response.status_code == 200

    codes = [event["event_code"] for event in response.json()]

    assert codes == expected_codes


def test_search_by_date_range(
    client,
    customer_headers,
    search_events,
):
    now = datetime.now(UTC)

    response = client.get(
        "/api/events/search",
        params={
            "date_from": (now + timedelta(days=15)).date().isoformat(),
            "date_to": (now + timedelta(days=25)).date().isoformat(),
        },
        headers=customer_headers,
    )

    assert response.status_code == 200

    codes = [event["event_code"] for event in response.json()]

    assert codes == ["SEARCH002"]


def test_search_excludes_deleted_events(
    client,
    admin_headers,
    customer_headers,
    search_events,
):
    event_id = search_events[0]["id"]

    response = client.delete(
        f"/api/events/{event_id}",
        headers=admin_headers,
    )

    assert response.status_code == 204

    response = client.get(
        "/api/events/search",
        params={"name": "tech"},
        headers=customer_headers,
    )

    assert response.status_code == 200

    codes = [event["event_code"] for event in response.json()]

    assert codes == ["SEARCH003"]


@pytest.mark.parametrize(
    "params",
    [
        {"min_price": -100},
        {"max_price": -100},
        {"min_price": 50000, "max_price": 10000},
        {"date_from": "invalid-date"},
        {
            "date_from": "2027-12-31",
            "date_to": "2027-01-01",
        },
        {"min_price": "abc"},
        {"max_price": "499.5"},
    ],
)
def test_search_rejects_invalid_filters(
    client,
    customer_headers,
    params,
):
    response = client.get(
        "/api/events/search",
        params=params,
        headers=customer_headers,
    )

    assert response.status_code == 422


def test_search_requires_authentication(client):
    response = client.get("/api/events/search")

    assert response.status_code == 401
