
# Eventora - Architecture Decision Records

## ADR-001: Layered Monolithic Architecture

Status: Accepted

Decision:
Use a layered monolith with clear separation between
routers, schemas, services and database operations.

Rationale:
The assessment has a limited development duration and does
not require distributed services.

Trade-off:
Independent service deployment is not supported, but
development and testing complexity are significantly reduced.

## ADR-002: FastAPI Backend

Status: Accepted

Decision:
Use Python 3.12 and FastAPI.

Rationale:
FastAPI provides request validation, dependency injection,
automatic API documentation and straightforward API testing.

Trade-off:
Some authentication and database functionality must be
configured explicitly.

## ADR-003: SQLite Database

Status: Accepted

Decision:
Use a persistent SQLite database with SQLAlchemy.

Rationale:
SQLite simplifies local setup and evaluator reproducibility.

Trade-off:
SQLite has limited concurrent write throughput compared
with PostgreSQL. It is sufficient for the assessment scope.

## ADR-004: Integer Monetary Values

Status: Accepted

Decision:
Represent monetary values as integer paise.

Rationale:
Avoid floating-point rounding errors.

Trade-off:
The frontend must convert minor units into display currency.

## ADR-005: Atomic Booking and Cancellation

Status: Accepted

Decision:
Use conditional database updates and transactions.

Rationale:
Prevent overbooking, double cancellation and partial writes.

Trade-off:
Transaction handling requires additional testing.

## ADR-006: Event Soft Deletion

Status: Accepted

Decision:
Soft-delete events and reject deletion when confirmed
bookings exist.

Rationale:
Preserve booking history and avoid invalidating reservations.

Trade-off:
Queries must explicitly exclude deleted events.

## ADR-007: Role-Based Authorization

Status: Accepted

Decision:
Public registration creates customer accounts only.
Administrator accounts are provisioned separately.

Rationale:
Prevent unauthorized privilege escalation.

Trade-off:
A documented admin provisioning command is required.

## ADR-008: Frontend Design System

Status: Accepted

Decision:
Use React, Tailwind CSS, shadcn/ui and Lucide icons.

Visual identity:
- Obsidian: #101114
- Accent lime: #C9F36B
- Canvas: #F7F8FA
- Surface: #FFFFFF
- Muted: #71717A

Typography:
- Space Grotesk for headings
- Inter for body text

Rationale:
Provide a consistent, accessible and professional interface
without developing every UI component from scratch.

Trade-off:
Additional component dependencies must be maintained.

## ADR-009: AI-Generated Visual Assets

Status: Proposed

Decision:
Use Higgsfield or another available image-generation tool
for decorative event cover images.

Rationale:
Improve visual quality while keeping application logic
independent of AI services.

Trade-off:
Asset generation must be time-boxed and AI usage documented.

## ADR-010: Test-Driven Development

Status: Accepted

Decision:
Follow genuine Red-Green-Refactor development.

Rationale:
Validate business requirements before implementation and
maintain a trustworthy development history.

Trade-off:
Requires disciplined incremental development and frequent
test execution.
