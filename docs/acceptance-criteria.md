
# Eventora - Acceptance Criteria

## 1. Purpose

This document defines testable acceptance criteria derived from
the project requirements and business rules.

Each feature will be developed using the Red-Green-Refactor
Test-Driven Development cycle.

## 2. Authentication

| ID | Scenario | Expected Result |
|---|---|---|
| AC-01 | Register with valid details | Customer account created |
| AC-02 | Register with an existing email | Registration rejected |
| AC-03 | Register with invalid input | Validation error |
| AC-04 | Register with admin role requested | Admin privileges not granted |
| AC-05 | Login with valid credentials | JWT access token returned |
| AC-06 | Login with incorrect password | Authentication rejected |
| AC-07 | Access protected API without token | Unauthorized response |
| AC-08 | Access protected API with invalid or expired token | Unauthorized response |
| AC-09 | Customer attempts admin operation | Forbidden response |

## 3. Event Management

| ID | Scenario | Expected Result |
|---|---|---|
| AC-10 | Admin creates a valid event | Event stored successfully |
| AC-11 | Admin creates duplicate event code | Request rejected |
| AC-12 | Admin updates event details | Event details updated |
| AC-13 | Admin updates event code to an existing code | Request rejected |
| AC-14 | Admin deletes an event | Event removed from active listings |
| AC-15 | Request a nonexistent event | Not found response |
| AC-16 | Retrieve upcoming events | Only future active events returned |
| AC-17 | Create event with negative price or seats | Validation error |
| AC-18 | Admin adds 50 seats | Available seats increase by 50 |
| AC-19 | Admin adds zero, negative or fractional seats | Request rejected |

## 4. Search and Filtering

| ID | Scenario | Expected Result |
|---|---|---|
| AC-20 | Search by event name | Matching events returned |
| AC-21 | Search by venue | Matching events returned |
| AC-22 | Filter by category | Matching category returned |
| AC-23 | Filter by date range | Events within range returned |
| AC-24 | Filter by price range | Events within range returned |
| AC-25 | Combine multiple filters | Events satisfy all filters |
| AC-26 | Search with no matches | Empty result returned |
| AC-27 | Provide an invalid filter range | Validation error |

## 5. Ticket Booking

| ID | Scenario | Expected Result |
|---|---|---|
| AC-28 | Book 2 tickets when 10 seats exist | Booking confirmed; 8 seats remain |
| AC-29 | Book exactly all remaining seats | Booking confirmed; zero seats remain |
| AC-30 | Book more tickets than available | Rejected; seats unchanged |
| AC-31 | Book zero tickets | Rejected; seats unchanged |
| AC-32 | Book negative tickets | Rejected; seats unchanged |
| AC-33 | Book fractional tickets | Rejected; seats unchanged |
| AC-34 | Book a sold-out event | Rejected |
| AC-35 | Book an event that has started | Rejected |
| AC-36 | Book a nonexistent event | Not found response |
| AC-37 | Book 2 tickets priced at 500 each | Total price equals 1000 |
| AC-38 | Complete a successful booking | User, event, quantity, total, timestamp and status stored |
| AC-39 | Change event price after booking | Original booking total remains unchanged |
| AC-40 | Two users compete for the last seats | No overbooking occurs |

## 6. Booking History and Cancellation

| ID | Scenario | Expected Result |
|---|---|---|
| AC-41 | User views personal bookings | Only their bookings returned |
| AC-42 | User has no bookings | Empty result returned |
| AC-43 | Owner cancels an eligible booking | Status becomes cancelled |
| AC-44 | Cancel a booking containing 2 tickets | Exactly 2 seats restored |
| AC-45 | Cancel an already cancelled booking | Rejected; seats unchanged |
| AC-46 | Cancel another user's booking | Rejected |
| AC-47 | Cancel after the event starts | Rejected |
| AC-48 | Cancel a nonexistent booking | Not found response |
| AC-49 | Concurrent cancellation requests | Seats restored only once |
| AC-50 | View cancelled booking history | Cancelled record remains available |

## 7. Frontend Acceptance Criteria

| ID | Scenario | Expected Result |
|---|---|---|
| AC-51 | Submit valid registration form | Account created successfully |
| AC-52 | Submit valid login form | Authenticated dashboard displayed |
| AC-53 | Load event dashboard | Upcoming events displayed |
| AC-54 | Apply search and filters | Matching events displayed |
| AC-55 | Select ticket quantity | Estimated total updates |
| AC-56 | View sold-out or started event | Booking control disabled |
| AC-57 | Complete successful booking | Confirmation and updated availability |
| AC-58 | Booking request fails | Clear error message displayed |
| AC-59 | View My Bookings | Personal booking records displayed |
| AC-60 | View eligible booking | Cancellation control available |
| AC-61 | View cancelled or started booking | Cancellation unavailable |
| AC-62 | Admin manages events | Create, update, delete and add seats work |
| AC-63 | Customer accesses admin functionality | Access denied |
| AC-64 | View application on mobile | Responsive layout without overflow |
| AC-65 | API request is loading | Loading indicator displayed |
| AC-66 | API returns empty result | Meaningful empty state displayed |
| AC-67 | API request fails | Error feedback and recovery option |
| AC-68 | Navigate using keyboard | Interactive controls remain accessible |

## 8. Data Integrity and Persistence

| ID | Scenario | Expected Result |
|---|---|---|
| AC-69 | Restart application | Stored users, events and bookings persist |
| AC-70 | Inspect stored passwords | No plaintext passwords stored |
| AC-71 | Booking transaction fails | No partial booking or seat update |
| AC-72 | Cancellation transaction fails | No partial cancellation or seat update |
| AC-73 | Delete event with booking history | Booking history remains consistent |

## 9. TDD Execution Policy

For every backend feature:

1. Select the relevant acceptance criterion.
2. Write a meaningful automated test.
3. Run the test and observe the expected failure.
4. Commit the failing test.
5. Implement the minimum functionality required.
6. Run the test and verify that it passes.
7. Commit the working implementation.
8. Refactor when necessary.
9. Run the regression suite.
10. Commit meaningful refactoring changes.

Do not manufacture failing tests or reconstruct Git history
to simulate TDD.

## 10. Test Priorities

### Priority 0 - Critical

- Authentication and authorization
- Unique event codes
- Ticket quantity validation
- Seat availability
- Booking price consistency
- Booking ownership
- Cancellation restrictions
- Seat restoration
- Persistent storage

### Priority 1 - High

- Event CRUD
- Search and filtering
- Booking history
- Concurrent booking protection
- Transaction rollback
- Frontend customer and admin workflows

### Priority 2 - Quality Enhancements

- Accessibility
- Loading and empty states
- Responsive layout verification
- Additional frontend automated tests

## 11. Test Completion Policy

Acceptance criteria represent planned behaviour, not executed
test results.

Related scenarios may be covered by parameterized tests.

Automated test results will be generated through actual test
execution. Frontend scenarios may additionally be verified
through documented manual testing.

All AI-assisted changes must be reviewed and attributed
according to the assessment's AI usage policy.
