
# Eventora - System Architecture

## 1. Architecture Overview

Eventora uses a layered monolithic architecture with a React
single-page application and a FastAPI REST backend.

The backend separates HTTP handling, business logic and
database persistence to improve maintainability and testability.

## 2. Architecture Layers

### Presentation Layer

- React pages and reusable components
- Responsive Tailwind CSS design
- Form validation and user feedback
- Centralized API client
- Customer and administrator interfaces

### Router Layer

- REST endpoint definitions
- Request and response handling
- Authentication dependencies
- HTTP status codes

### Schema Layer

- Pydantic request validation
- Response serialization
- Strict validation of ticket and seat quantities

### Service Layer

- Authentication workflows
- Event management
- Booking business rules
- Cancellation business rules
- Transaction boundaries

### Data Access Layer

- SQLAlchemy database operations
- Event queries and filtering
- Atomic seat updates
- Persistent booking records

### Database Layer

- SQLite file-based database
- Primary and foreign keys
- Unique constraints
- Data integrity constraints

## 3. Database Design

### Users

| Field | Type | Constraint |
|---|---|---|
| id | Integer | Primary key |
| name | String | Required |
| email | String | Unique, required |
| password_hash | String | Required |
| role | String | customer or admin |
| created_at | DateTime | Required |

### Events

| Field | Type | Constraint |
|---|---|---|
| id | Integer | Primary key |
| event_code | String | Unique, required |
| name | String | Required |
| venue | String | Required |
| category | String | Required |
| event_datetime | DateTime | Required |
| ticket_price | Integer | Non-negative, in paise |
| available_seats | Integer | Non-negative |
| is_deleted | Boolean | Default false |

### Bookings

| Field | Type | Constraint |
|---|---|---|
| id | Integer | Primary key |
| user_id | Integer | Foreign key to users |
| event_id | Integer | Foreign key to events |
| ticket_count | Integer | Greater than zero |
| total_price | Integer | Non-negative, in paise |
| booked_at | DateTime | Required |
| status | String | confirmed or cancelled |

## 4. Entity Relationships

- One user can have many bookings.
- One event can have many bookings.
- Every booking belongs to exactly one user and one event.
- Foreign key enforcement must be enabled in SQLite.

## 5. Authentication Architecture

- Public registration creates customer accounts only.
- Passwords are hashed using Argon2.
- Successful login returns a signed JWT access token.
- Protected endpoints validate token signature and expiration.
- The authenticated user's identity and role are resolved
  securely by the backend.
- Admin accounts are provisioned through a dedicated seed
  command using environment configuration.
- Secrets are stored in environment variables.

## 6. Authorization

- Event listing and search require authentication.
- Event creation, update, deletion and seat addition
  require administrator privileges.
- Booking history is restricted to the authenticated user.
- Booking cancellation is restricted to the booking owner.
- Frontend route restrictions do not replace backend checks.

## 7. Booking Transaction

1. Validate authentication and ticket quantity.
2. Begin a database transaction.
3. Atomically decrement available seats only when the event
   is active, has not started and has sufficient seats.
4. Verify that the conditional update succeeded.
5. Calculate total price using the event's current price
   within the same transaction.
6. Create a confirmed booking record.
7. Commit the transaction.
8. Roll back all changes if any operation fails.

Concurrent requests must not cause negative seat availability.

## 8. Cancellation Transaction

1. Authenticate the user.
2. Verify booking ownership.
3. Verify that the event has not started.
4. Atomically change booking status from confirmed to cancelled.
5. Verify that the status transition succeeded.
6. Restore the booked ticket quantity to the event.
7. Commit the transaction.
8. Roll back all changes if any operation fails.

Concurrent or repeated cancellation requests must not restore
seats more than once.

## 9. Event Deletion Policy

Event deletion is implemented as soft deletion.

Deleted events are excluded from upcoming event listings
and search results and cannot accept new bookings.

Existing booking records remain available to their owners.

As a project-level safety decision, deletion of an event with
confirmed bookings is rejected with a conflict response.

This avoids silently invalidating customer reservations.

## 10. Monetary and Time Handling

- Monetary values are represented using integer paise.
- Booking totals are stored permanently at booking time.
- Event price changes do not modify existing booking totals.
- Timestamps are normalized to UTC.
- An event is bookable only before its start time.
- API timestamps use ISO 8601 formatting.

## 11. Search Strategy

- Search by event name and venue.
- Filter by category, date range and price range.
- Support combined filters.
- Use case-insensitive text matching.
- Exclude deleted and started events.
- Validate filter ranges.
- Return an empty list when no events match.

## 12. Error Handling

The backend provides consistent and meaningful error responses.

| Status | Meaning |
|---|---|
| 200 | Successful request |
| 201 | Resource created |
| 204 | Successful deletion |
| 401 | Missing or invalid authentication |
| 403 | Insufficient permissions |
| 404 | Resource not found |
| 409 | Business-rule conflict |
| 422 | Invalid request data |
| 500 | Unexpected server error |

## 13. Testing Architecture

- Pytest for backend automated testing.
- HTTPX and FastAPI TestClient for API tests.
- Isolated temporary SQLite databases for test execution.
- Reusable fixtures for users, events and authentication.
- Parameterized tests for invalid input scenarios.
- Transaction and concurrency tests for critical operations.
- Vitest and React Testing Library for frontend testing.
- Manual end-to-end workflow verification.

## 14. Deployment Architecture

The application supports local execution using:

- FastAPI development server
- Vite development server
- Persistent SQLite database file

Live deployment is optional.

The local application must remain fully functional without
external paid services or AI generation APIs.
