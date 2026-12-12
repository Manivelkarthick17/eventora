
# Eventora - Software Requirements Specification

## 1. Project Overview

Eventora is a full-stack event ticket booking and management
platform developed for the Incubyte Software Craftsmanship
Assessment.

The system enables users to discover events, book tickets,
manage reservations and cancel eligible bookings. Administrators
can manage events and available seating.

## 2. Project Objectives

- Provide secure user authentication and authorization.
- Simplify event discovery and ticket booking.
- Maintain accurate seat availability.
- Preserve booking records and transaction history.
- Provide a responsive and accessible user interface.
- Demonstrate test-driven development and clean architecture.
- Maintain transparent and responsible AI collaboration.

## 3. User Roles

### Customer

- Register and log in.
- View upcoming events.
- Search and filter events.
- Book tickets.
- View personal bookings.
- Cancel eligible bookings.

### Administrator

- Access protected administrative functionality.
- Create events.
- Update events.
- Delete events.
- Add available seats.

## 4. Functional Requirements

### Authentication

- FR-01: Users shall be able to register.
- FR-02: Users shall be able to log in.
- FR-03: Protected endpoints shall require valid authentication.
- FR-04: Administrative operations shall require admin privileges.

### Event Management

- FR-05: Administrators shall be able to create events.
- FR-06: Administrators shall be able to update events.
- FR-07: Administrators shall be able to delete events.
- FR-08: Authenticated users shall be able to view upcoming events.
- FR-09: Users shall be able to search events by name and venue.
- FR-10: Users shall be able to filter events by category,
  date range and price range.
- FR-11: Administrators shall be able to add available seats.

### Ticket Booking

- FR-12: Users shall be able to book one or more tickets.
- FR-13: Successful bookings shall decrease available seats.
- FR-14: Every successful booking shall be stored persistently.
- FR-15: Users shall be able to view their own bookings.
- FR-16: Users shall be able to cancel eligible bookings.
- FR-17: Successful cancellations shall restore available seats.

### Frontend

- FR-18: Provide registration and login forms.
- FR-19: Provide an upcoming events dashboard.
- FR-20: Provide event search and filtering controls.
- FR-21: Provide ticket quantity selection and booking controls.
- FR-22: Disable booking for sold-out or started events.
- FR-23: Provide a My Bookings page.
- FR-24: Provide cancellation controls for eligible bookings.
- FR-25: Provide administrative event management controls.
- FR-26: Provide a visually appealing and responsive interface.

## 5. Business Rules

- BR-01: Every event shall have a unique identifier.
- BR-02: Event codes must be unique.
- BR-03: Duplicate event codes must be rejected during creation
  and update with a clear error.
- BR-04: Ticket quantity must be a whole number of at least one.
- BR-05: Ticket quantity must not exceed available seats.
- BR-06: Invalid bookings must not modify seat availability.
- BR-07: Events that have already started cannot be booked.
- BR-08: Booking totals must use the ticket price at booking time.
- BR-09: Bookings must have confirmed or cancelled status.
- BR-10: Only the booking owner can cancel a booking.
- BR-11: Cancellation is permitted only before the event starts.
- BR-12: Cancellation must restore the booked ticket quantity.
- BR-13: A booking cannot be cancelled more than once.

## 6. Required Data

### Event

- Unique identifier
- Unique event code
- Name
- Venue
- Category
- Event date and time
- Ticket price
- Available seats

### Booking

- Booking identifier
- Associated user
- Associated event
- Number of tickets
- Total price at booking time
- Booking date and time
- Booking status

## 7. Required API Endpoints

| Method | Endpoint | Access |
|--------|----------|--------|
| POST | /api/auth/register | Public |
| POST | /api/auth/login | Public |
| POST | /api/events | Admin |
| GET | /api/events | Authenticated |
| GET | /api/events/search | Authenticated |
| PUT | /api/events/:id | Admin |
| DELETE | /api/events/:id | Admin |
| POST | /api/events/:id/book | Authenticated |
| POST | /api/events/:id/add-seats | Admin |
| GET | /api/bookings/me | Authenticated |
| POST | /api/bookings/:id/cancel | Booking owner |

## 8. Assessment Constraints

- Use a persistent database.
- Implement a RESTful backend.
- Implement token-based authentication.
- Develop a modern single-page frontend.
- Write tests before implementing functionality.
- Demonstrate Red-Green-Refactor through Git history.
- Follow clean coding and SOLID principles.
- Maintain frequent and descriptive Git commits.
- Include AI co-authorship in every AI-assisted commit.
- Preserve complete AI session histories.
- Include the mandatory My AI Usage README section.
- Use a fresh repository created for this assessment.

## 9. Proposed Engineering Quality Requirements

These are additional project-level quality decisions.

- NFR-01: Passwords must be securely hashed.
- NFR-02: Authorization must be enforced by the backend.
- NFR-03: Booking and cancellation operations must be atomic.
- NFR-04: Concurrent bookings must not cause overbooking.
- NFR-05: Monetary calculations must avoid floating-point errors.
- NFR-06: Timestamps must be handled consistently.
- NFR-07: Secrets must not be committed to version control.
- NFR-08: Business logic must be independently testable.
- NFR-09: API errors must be clear and consistent.
- NFR-10: Frontend controls must support keyboard navigation.
- NFR-11: Frontend must handle loading, empty and error states.
- NFR-12: Project setup must be reproducible.
- NFR-13: Booking history must remain consistent after event updates.

## 10. Selected Technology Stack

- Backend: Python 3.12 and FastAPI
- ORM: SQLAlchemy
- Database: SQLite
- Authentication: JWT
- Password hashing: Argon2
- Validation: Pydantic
- Frontend: React and Vite
- Styling: Tailwind CSS
- UI components: shadcn/ui
- Backend testing: Pytest and HTTPX
- Frontend testing: Vitest and React Testing Library
- Version control: Git
- CI: GitHub Actions, if time permits

## 11. Assumptions and Design Decisions

The following decisions are proposed where the assessment
does not specify exact implementation behaviour.

- Public registration creates customer accounts only.
- Administrator accounts are provisioned securely.
- Ticket prices are represented using integer minor currency units.
- Event timestamps are normalized to UTC.
- Adding seats requires a positive whole number.
- Event deletion must not corrupt existing booking history.
- Search filters may be combined.
- Event imagery is decorative and does not affect booking logic.

Detailed implementation decisions will be documented separately.

## 12. Out of Scope

- Online payment gateway integration
- Assigned seating and interactive seat maps
- Email and SMS notifications
- QR code ticket verification
- Social login
- Recommendation systems
- AI chatbot
- Microservices architecture

These features are excluded to prioritize mandatory requirements
within the available assessment duration.

## 13. Deliverables

- Complete backend and frontend source code
- Public Git repository or Git bundle
- Comprehensive README with local setup instructions
- Application screenshots
- Automated test report
- Complete AI session histories in the prompts directory
  or public share links
- My AI Usage documentation
- Optional live deployment

## 14. Definition of Done

The project is considered complete when:

- All mandatory functional requirements are implemented.
- All required API endpoints are operational.
- All critical business rules are covered by meaningful tests.
- Automated tests pass.
- Customer and administrator workflows work end to end.
- The frontend is responsive and visually consistent.
- The production frontend build succeeds.
- The project can be run using documented instructions.
- Git history demonstrates genuine incremental development.
- AI contributions are transparently documented.
- All mandatory submission deliverables are available.

## 15. Requirement Source

Incubyte - TDD Kata: Event Ticket Booking System assessment
document and subsequent technology-stack clarification.
