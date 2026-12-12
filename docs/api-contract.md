
# Eventora - REST API Contract

Base URL: http://localhost:8000/api

Content-Type: application/json

Protected endpoints require:

Authorization: Bearer <access_token>

All monetary values are integer paise.
All timestamps use ISO 8601 with UTC normalization.

## 1. Authentication

### POST /auth/register

Access: Public

Request:

```json
{
  "name": "Demo User",
  "email": "demo@example.com",
  "password": "DemoPassword123!"
}
```

Success: 201 Created

```json
{
  "id": 1,
  "name": "Demo User",
  "email": "demo@example.com",
  "role": "customer"
}
```

Errors: 409 duplicate email, 422 invalid input.

### POST /auth/login

Access: Public

Request:

```json
{
  "email": "demo@example.com",
  "password": "DemoPassword123!"
}
```

Success: 200 OK

```json
{
  "access_token": "<jwt>",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "name": "Demo User",
    "role": "customer"
  }
}
```

Errors: 401 invalid credentials, 422 invalid input.

## 2. Event Management

### POST /events

Access: Admin

Request:

```json
{
  "event_code": "EVT001",
  "name": "Future of AI Summit",
  "venue": "Chennai Convention Centre",
  "category": "Technology",
  "event_datetime": "2027-06-20T10:00:00Z",
  "ticket_price": 49900,
  "available_seats": 100
}
```

Success: 201 Created

Returns the created event with its generated ID.

Errors: 401, 403, 409 duplicate event code, 422.

### GET /events

Access: Authenticated

Success: 200 OK

Returns a JSON array of upcoming, non-deleted events.

### GET /events/search

Access: Authenticated

Optional query parameters:

- name
- venue
- category
- date_from
- date_to
- min_price
- max_price

Example:

/events/search?category=Technology&max_price=100000

Success: 200 OK

Returns a JSON array of matching upcoming events.

Invalid filter ranges return 422.

### PUT /events/{id}

Access: Admin

Request: Complete event details using the creation schema.

Success: 200 OK

Returns the updated event.

Errors: 401, 403, 404, 409, 422.

### DELETE /events/{id}

Access: Admin

Success: 204 No Content

Soft-deletes the event.

Events with confirmed bookings return 409 Conflict.

Errors: 401, 403, 404, 409.

## 3. Ticket Booking

### POST /events/{id}/book

Access: Authenticated

Request:

```json
{
  "tickets": 2
}
```

Success: 201 Created

```json
{
  "id": 1,
  "user_id": 1,
  "event_id": 1,
  "ticket_count": 2,
  "total_price": 99800,
  "booked_at": "2026-12-13T08:00:00Z",
  "status": "confirmed"
}
```

Errors:

- 401: Unauthorized
- 404: Event not found
- 409: Insufficient seats or event already started
- 422: Invalid ticket quantity

### POST /events/{id}/add-seats

Access: Admin

Request:

```json
{
  "seats": 50
}
```

Success: 200 OK

Returns the updated event.

Errors: 401, 403, 404, 422.

### GET /bookings/me

Access: Authenticated

Success: 200 OK

Returns a JSON array of the user's confirmed and cancelled
bookings, including associated event information.

### POST /bookings/{id}/cancel

Access: Booking owner

Request body: Not required.

Success: 200 OK

Returns the updated booking with status cancelled.

Errors:

- 401: Unauthorized
- 403: Booking belongs to another user
- 404: Booking not found
- 409: Already cancelled or event already started

## 4. Error Response Format

Business-rule errors use:

```json
{
  "detail": "Insufficient available seats."
}
```

Request validation errors use FastAPI's standard
422 validation error format.

The frontend API client must handle both formats.

## 5. Validation Policy

- Ticket and added-seat quantities must be strict integers.
- Boolean, fractional and string quantities are rejected.
- Ticket quantity and added seats must be positive.
- Event prices and available seats cannot be negative.
- Email addresses must be valid.
- Event codes must not be empty.
- Date and price ranges must be valid.
- Passwords must contain at least eight characters.

## 6. Contract Status

This document defines the proposed API contract before
implementation.

Changes must be documented and verified against the
acceptance criteria.
