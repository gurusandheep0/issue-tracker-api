# Team Issue Tracker API

A portfolio-ready backend project based on practical intern work: developing Python components, debugging application behavior, writing tests, and collaborating through Git.

## Real-world use case

Development and support teams use this API to report bugs, assign ownership, prioritize work, move issues through a lifecycle, and retain an audit trail of every change.

## Features

- User registration and secure token-based authentication
- PBKDF2 password hashing; only hashed session tokens are stored
- Create, list, filter, assign, and update issues
- Status lifecycle: `open`, `in_progress`, `resolved`, `closed`
- Priority levels and pagination
- Immutable activity history for traceability
- SQLite locally; configurable database URL for deployment
- Interactive OpenAPI documentation and automated API tests

## Run locally

Requires Python 3.11 or newer.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app
```

Open `http://127.0.0.1:8000/docs`. Register a user, log in, and use the returned bearer token through the **Authorize** button.

On shared development machines where the OS file-watch limit is already exhausted,
use polling when you need automatic reloads:

```bash
WATCHFILES_FORCE_POLLING=true uvicorn app.main:app --reload
```

Run tests:

```bash
pytest -q
```

## Example workflow

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"name":"Asha","email":"asha@example.com","password":"StrongPass123"}'

curl -X POST http://localhost:8000/api/v1/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"asha@example.com","password":"StrongPass123"}'

curl -X POST http://localhost:8000/api/v1/issues \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer YOUR_TOKEN' \
  -d '{"title":"Payment callback failing","description":"Callback returns 500 for valid payments","priority":"critical"}'
```

## Project structure

```text
app/
  main.py          Application setup and health endpoint
  database.py      SQLAlchemy engine and session lifecycle
  models.py        Database models and domain enums
  schemas.py       Request validation and response contracts
  security.py      Password and token security
  dependencies.py  Authentication dependency
  routers/         Versioned authentication and issue endpoints
tests/              Integration tests for core workflows
```

## Resume-ready description

**Team Issue Tracker API — Python, FastAPI, SQLAlchemy, SQLite, Pytest**

- Developed a REST API for issue reporting, assignment, prioritization, and lifecycle management.
- Implemented secure authentication, input validation, filtering, pagination, and audit logging.
- Added integration tests for authentication, duplicate handling, authorization, and issue workflows.
- Structured the application into models, schemas, dependencies, and routers to support team-based development.

## Production improvements

For a larger deployment, add Alembic migrations, PostgreSQL, role-based authorization, structured logging, rate limiting, CI checks, and containerization.
