# Eventora

> Experiences worth showing up for.

Eventora is an event discovery and ticket-booking application built for the
Incubyte Software Craftsmanship Assessment. Customers can discover upcoming
events, book tickets and manage cancellations. Administrators can manage event
details and seat inventory.

## Features

- Customer registration and JWT-based login.
- Protected customer and administrator routes.
- Event discovery with name, venue, category, date and price filters.
- Ticket booking with quantity and availability checks.
- Booking history and eligible booking cancellation.
- Administrator event creation, editing, deletion and seat management.
- Indian rupee display for ticket prices stored as integer paise.
- Responsive interface with loading, empty and error states.

## Technology stack

| Area | Technologies |
|---|---|
| Frontend | React 19, TypeScript, Vite 6, Tailwind CSS 4 |
| Routing and HTTP | React Router 7, Axios |
| UI | Lucide React, Motion, Sonner |
| Frontend tests | Vitest 5, React Testing Library, jsdom |
| Backend | Python 3.12, FastAPI, Pydantic, SQLAlchemy |
| Database | SQLite |
| Authentication | JWT and Argon2 password hashing |
| Backend tests | Pytest, HTTPX, pytest-cov |

Use Node.js 22.14.0 and npm 10.9.2 for the frontend.

## Architecture

The project is a layered FastAPI backend and a React single-page application.
The backend separates HTTP routes, Pydantic schemas, services, repositories,
SQLAlchemy models and database configuration. The frontend separates API
clients, shared components, authentication context, feature pages, routes,
types and utilities.

```text
backend/
  app/
    api/routes/       Authentication, event and booking endpoints
    core/             Configuration and JWT/password security
    db/               SQLAlchemy engine and session setup
    models/           User, event and booking models
    repositories/     Database access
    schemas/          Request and response validation
    services/         Authentication, event and booking rules
  tests/
    integration/      API and business-rule tests
    unit/             Database, configuration and CLI tests
frontend/
  src/
    api/              Axios client and backend endpoint functions
    components/       Shared dialogs and application layouts
    context/          Authentication state
    features/         Admin, auth, bookings and event discovery
    routes/           Protected route handling
    types/            API and domain types
    utils/            Date, currency and error formatting
    test/             Vitest setup
docs/                 Requirements, API contract and architecture
prompts/              AI collaboration records
```

## Run locally

### Backend

From PowerShell:

```powershell
cd E:\event\backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend\.env` and set `JWT_SECRET_KEY` to a private, randomly generated
value of at least 32 characters. Do not commit `.env` or share its contents.
The example configures SQLite at `sqlite:///./eventora.db`.

Start the API from the `backend` directory:

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Health check: <http://127.0.0.1:8000/api/health>. Interactive API
documentation: <http://127.0.0.1:8000/docs>.

### Frontend

In a second PowerShell window:

```powershell
cd E:\event\frontend
npm ci
npm run dev
```

Open <http://127.0.0.1:5173>. Vite proxies `/api` requests to
`http://127.0.0.1:8000`; no frontend secret or backend credential is needed.

## Administrator account

Public registration always creates a customer account. To provision an
administrator, run the existing interactive CLI from the backend directory
after configuring `.env`:

```powershell
cd E:\event\backend
.\.venv\Scripts\Activate.ps1
python -m app.cli
```

The CLI prompts for the administrator's name, email and password, asks for
password confirmation, and stores the password as an Argon2 hash. Do not put
administrator credentials in source code or commit them.

## API endpoints

Protected endpoints require `Authorization: Bearer <access_token>`.
Ticket prices and booking totals are integer paise; API timestamps are ISO 8601
and normalized to UTC.

| Method | Endpoint | Access |
|---|---|---|
| `POST` | `/api/auth/register` | Public |
| `POST` | `/api/auth/login` | Public |
| `GET` | `/api/events` | Authenticated |
| `GET` | `/api/events/search` | Authenticated |
| `POST` | `/api/events` | Admin |
| `PUT` | `/api/events/{id}` | Admin |
| `DELETE` | `/api/events/{id}` | Admin |
| `POST` | `/api/events/{id}/add-seats` | Admin |
| `POST` | `/api/events/{id}/book` | Authenticated |
| `GET` | `/api/bookings/me` | Authenticated |
| `POST` | `/api/bookings/{id}/cancel` | Booking owner |
| `GET` | `/api/health` | Public |

Search accepts optional `name`, `venue`, `category`, `date_from`, `date_to`,
`min_price` and `max_price` query parameters. See
[`docs/api-contract.md`](docs/api-contract.md) for request, response and error
details.

## Tests and verification

Run backend tests from `backend`:

```powershell
python -m pytest
python -m pytest --cov=app --cov-branch --cov-report=term-missing
```

Run frontend checks from `frontend`:

```powershell
npm test
npm run test:coverage
npm run build
npm run lint
npm audit
```

### Recorded results

- The existing backend JUnit report at
  [`docs/backend-test-results.xml`](docs/backend-test-results.xml) records
  **190 tests, 0 failures and 0 errors**. The project context reports 92%
  backend coverage; the backend suite was not rerun for this README update.
- The last full frontend run recorded **25 tests passing** and **82.18%
  statement coverage**. Frontend build, lint and `npm audit` also passed in
  that run; the audit reported zero vulnerabilities.
- After the admin-dialog focus fix, the focused admin and dialog test files
  passed **5 tests**. The full frontend suite, build, lint and audit were not
  rerun after that focused change.

These are recorded results, not a claim that every check was rerun for this
submission.

## Screenshots

Add current screenshots of the discovery page, booking history, sign-in page
and administrator event management here before submission. No screenshot files
are currently referenced by this README.

## Known limitations

- Payment processing, assigned seating, notifications and QR ticket
  verification are outside the assessment scope.
- The frontend stores its JWT in browser local storage; use HTTPS and review
  the authentication storage strategy before production deployment.
- The application has not been deployed or verified against a production
  environment.
- The latest admin focus regression was covered by targeted tests; the complete
  frontend suite and all end-to-end workflows should be rerun before final
  submission.
- AI session records must remain complete in `prompts/`; summaries are not a
  substitute for original conversation histories.

## My AI Usage

ChatGPT and GitHub Copilot were used as development assistants during the
assessment.

- **ChatGPT** helped review requirements and backend API contracts, plan
  frontend work, implement and refine frontend features, prepare tests and
  documentation, and investigate the admin-dialog focus regression.
- **GitHub Copilot** was used in VS Code for code suggestions and development
  assistance while working in the repository.
- Suggestions were checked against the existing API contracts and source,
  and relevant frontend tests, builds, lint and dependency audits were run
  where recorded above. AI assistance did not replace backend authorization
  or server-side validation.

**Reflection:** AI assistance helped accelerate implementation and expose
integration details, but suggestions still required review and verification.
In particular, the dialog focus issue required a regression test to identify
the lifecycle cause instead of relying on visual inspection alone. Preserve
the complete original AI conversation histories in `prompts/` for assessment
review.
