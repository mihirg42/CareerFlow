# CareerFlow

CareerFlow is a RESTful backend platform for managing job applications, tracking application progress, and scheduling interviews.

Built with FastAPI, PostgreSQL, and SQLAlchemy, it demonstrates layered architecture, relational database design, dependency injection, atomic transactions, schema migrations, and automated testing.

## Project Status

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-279%20passed-brightgreen)
![Coverage](https://img.shields.io/static/v1?label=Coverage&message=97.26%25&color=brightgreen)

| Metric | Result |
|---|---:|
| Development milestone | Day 11 — Atomic transactions (Completed) |
| REST API endpoints | 15 |
| Database tables | 5 |
| PostgreSQL ENUM types | 3 |
| Alembic migrations | 2 |
| Passing Python tests | 279 |
| Statement coverage | 97.26% |
| Failed or skipped tests | 0 |

## Features

### Application Management

- Create, retrieve, update, and delete job applications.
- Track application status and maintain status history.
- Enforce valid status transitions.
- Store company information, job URLs, salary expectations, and notes.
- Filter records by user ownership.

### Interview Management

- Manage multiple interview rounds per application.
- Track schedules, interview types, statuses, and feedback.
- Prevent duplicate rounds and invalid schedules.
- Automatically delete associated interviews when an application is deleted.
- Atomically schedule interviews and update application status.

### Engineering Highlights

- Controller–Service–Repository architecture.
- Abstract repository interfaces and dependency inversion.
- PostgreSQL and in-memory repository implementations.
- Request-scoped dependency injection.
- Shared database transactions with automatic commit and rollback.
- SQLAlchemy ORM relationships and eager loading.
- Concurrency-safe company deduplication using `ON CONFLICT`.
- Database-level constraints and cascading deletion.
- Version-controlled schema migrations.
- Unit, API, database, migration, and transaction integration tests.

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Backend | FastAPI, Pydantic, Uvicorn |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Database driver | Psycopg |
| Testing | pytest, pytest-cov, HTTPX |
| Package management | uv |
| Version control | Git, GitHub |

## Architecture

```mermaid
flowchart TD
    A[HTTP Client] --> B[FastAPI Router]
    B --> C[Service Layer]
    C --> D[Repository Interface]
    D --> E[PostgreSQL Repository]
    D --> F[In-Memory Repository]
    E --> G[SQLAlchemy Session]
    G --> H[SQLAlchemy Engine]
    H --> I[(PostgreSQL)]
    J[Alembic] --> I
```

| Layer | Responsibility |
|---|---|
| Router | HTTP requests, validation, responses, error handling |
| Service | Business rules and workflow orchestration |
| Repository | Persistence abstraction and data access |
| ORM | Object mapping, relationships, and SQL execution |
| Database | Durable storage and relational integrity |

Services depend on abstract repository interfaces rather than concrete implementations, enabling isolated testing and interchangeable persistence layers.

## Project Structure

```text
CareerFlow/
├── app/
│   ├── db/                  # Database configuration and Sessions
│   ├── models/              # SQLAlchemy ORM models
│   ├── repositories/        # Persistence implementations
│   ├── routers/             # REST API endpoints
│   ├── schemas/             # Pydantic schemas
│   ├── services/            # Business logic
│   ├── dependencies.py      # Dependency injection
│   ├── exceptions.py        # Domain exceptions
│   └── main.py              # FastAPI entry point
├── alembic/                 # Database migrations
├── database/                # SQL scripts and constraint tests
├── exercises/               # Engineering experiments
├── tests/
│   └── integration/        # PostgreSQL integration tests
├── .env.example
├── alembic.ini
├── pytest.ini
├── pyproject.toml
├── uv.lock
└── README.md
```

## Database Design

```mermaid
erDiagram
    USERS ||--o{ APPLICATIONS : owns
    COMPANIES ||--o{ APPLICATIONS : receives
    APPLICATIONS ||--o{ INTERVIEWS : contains
    APPLICATIONS ||--o{ APPLICATION_STATUS_HISTORY : tracks
```

| Table | Purpose |
|---|---|
| `users` | User information |
| `companies` | Unique company records |
| `applications` | Job application details |
| `application_status_history` | Application status changes |
| `interviews` | Interview rounds and scheduling |

The schema uses database-generated identities, native PostgreSQL ENUMs, foreign keys, UNIQUE constraints, CHECK constraints, and timezone-aware timestamps.

Application deletion cascades to interviews and status history. User and company deletion is restricted while dependent applications exist.

Application priority is currently supported at the database and ORM layers.

## API Reference

### Applications

| Method | Endpoint | Success |
|---|---|---:|
| GET | `/applications` | 200 |
| GET | `/applications/{id}` | 200 |
| POST | `/applications` | 201 |
| PUT | `/applications/{id}` | 200 |
| PATCH | `/applications/{id}/status` | 200 |
| DELETE | `/applications/{id}` | 204 |

### Interviews

| Method | Endpoint | Success |
|---|---|---:|
| GET | `/interviews` | 200 |
| GET | `/interviews/{id}` | 200 |
| GET | `/applications/{id}/interviews` | 200 |
| POST | `/interviews` | 201 |
| PUT | `/interviews/{id}` | 200 |
| PATCH | `/interviews/{id}/status` | 200 |
| DELETE | `/interviews/{id}` | 204 |
| POST | `/applications/{id}/schedule-interview` | 201 |

### General

| Method | Endpoint | Success |
|---|---|---:|
| GET | `/health` | 200 |

### Error Responses

| Status | Meaning |
|---|---|
| 404 | Resource not found |
| 409 | Business rule violation or duplicate interview round |
| 422 | Invalid request or interview schedule |

## Business Rules

### Application Status Transitions

```mermaid
stateDiagram-v2
    [*] --> APPLIED
    APPLIED --> SHORTLISTED
    APPLIED --> REJECTED
    APPLIED --> WITHDRAWN
    SHORTLISTED --> INTERVIEW
    SHORTLISTED --> REJECTED
    SHORTLISTED --> WITHDRAWN
    INTERVIEW --> OFFERED
    INTERVIEW --> REJECTED
    INTERVIEW --> WITHDRAWN
    OFFERED --> WITHDRAWN
```

Actual status changes automatically create history records.
Retaining the current status does not create redundant history.

### Interview Rules

- Applications must be SHORTLISTED or INTERVIEW before creating interviews.
- Round numbers must be unique within an application.
- New interview schedules must not be in the past.
- Interview schedules must be timezone-aware.
- Interview duration and round numbers must be positive.
- Parent application IDs cannot be changed after creation.
- SCHEDULED interviews can transition to COMPLETED or CANCELLED.
- COMPLETED and CANCELLED are terminal interview statuses.

## Transaction Management

CareerFlow uses a shared, request-scoped SQLAlchemy Session.

```mermaid
flowchart TD
    A[HTTP Request] --> B[Create Session]
    B --> C[Execute Business Logic]
    C --> D[Repository Operations]
    D --> E{Successful?}
    E -->|Yes| F[Commit]
    E -->|No| G[Rollback]
    F --> H[Close Session]
    G --> H
```

The database dependency owns transaction completion.
Services and repositories do not commit independently.

```python
def get_db():
    db = SessionLocal()

    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
```

PostgreSQL transactions provide ACID guarantees:

- **Atomicity:** related writes succeed or fail together.
- **Consistency:** database constraints preserve valid data.
- **Isolation:** concurrent transactions follow the configured isolation level.
- **Durability:** committed changes survive failures under normal database durability guarantees.

### Transaction Operations

| Operation | Purpose |
|---|---|
| `flush()` | Execute pending SQL without committing |
| `commit()` | Flush and commit the transaction |
| `rollback()` | Undo uncommitted changes |
| `SessionLocal.begin()` | Manage Session and transaction lifecycle |
| `begin_nested()` | Establish a SAVEPOINT |
| `no_autoflush` | Temporarily disable query-triggered autoflush |

## Atomic Interview Scheduling

```http
POST /applications/{id}/schedule-interview
```

Example request:

```json
{
    "round_number": 1,
    "interview_type": "TECHNICAL",
    "scheduled_at": "2030-01-10T10:00:00+05:30",
    "duration_minutes": 60,
    "meeting_url": "https://example.com/interview"
}
```

The endpoint performs the following operations within one transaction:

1. Validate application ownership and eligibility.
2. Validate the interview schedule and round number.
3. Create the interview.
4. Transition SHORTLISTED applications to INTERVIEW.
5. Record application status history.
6. Return the application and interview records.

```mermaid
flowchart TD
    A[Schedule Interview] --> B[Validate Application]
    B --> C[Insert Interview]
    C --> D{Application Status}
    D -->|SHORTLISTED| E[Update Status to INTERVIEW]
    E --> F[Insert Status History]
    D -->|INTERVIEW| G[Commit Transaction]
    F --> G
```

If any operation fails, all uncommitted changes are rolled back.

Applications already in INTERVIEW can receive additional interview rounds without redundant status history.

The existing `POST /interviews` endpoint retains its original behaviour and does not automatically update application status.

## ORM Relationships and Query Optimization

SQLAlchemy models define typed, bidirectional relationships between users, companies, applications, interviews, and status history.

The application repository uses joined eager loading for company retrieval.

Loading strategy experiments were conducted using 21 applications, four distinct companies, and five interview records.

| Loading Strategy | Observed SELECT Queries |
|---|---:|
| Lazy company loading | 5 |
| Joined company loading | 1 |
| Select-in interview loading | 2 |
| Joined interview loading | 1 |
| Raise loading experiment | 1 |

These measurements demonstrate query-count differences rather than execution-time improvements.

## Transaction Experiments

The experiments in `exercises/day11_transactions.py` demonstrate:

| Experiment | Observed Result |
|---|---|
| Transaction visibility | Other Sessions see inserted records after commit |
| Rollback and identity | Rolled-back records disappear; identity advancement is retained |
| Transaction context manager | Automatic commit on success and rollback on failure |
| Failed Session recovery | Explicit rollback restores Session usability |
| SAVEPOINT | Nested failure does not discard valid outer writes |
| Autoflush | ORM queries flush pending writes unless autoflush is disabled |

All six experiments produced their expected results locally.

Run:

```bash
uv run python -m exercises.day11_transactions
```

Use only the dedicated test database for these experiments.

## Getting Started

### Prerequisites

- Python compatible with `pyproject.toml`
- PostgreSQL
- uv
- Git

### Installation

```bash
git clone https://github.com/mihirg42/CareerFlow.git
cd CareerFlow
uv sync
```

### Database Setup

Create a PostgreSQL role and three separate databases using an administrative account:

```sql
CREATE ROLE careerflow_user
WITH LOGIN PASSWORD 'your_password';

CREATE DATABASE careerflow OWNER careerflow_user;

CREATE DATABASE careerflow_test OWNER careerflow_user;

CREATE DATABASE careerflow_migration_test OWNER careerflow_user;
```

| Database | Purpose |
|---|---|
| `careerflow` | Development |
| `careerflow_test` | Integration and transaction testing |
| `careerflow_migration_test` | Destructive migration testing |

Never run destructive tests against development or production databases.

### Environment Configuration

```bash
cp .env.example .env
```

Configure:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=careerflow
DB_USER=careerflow_user
DB_PASSWORD=your_password

DEV_USER_ID=1

TEST_DATABASE_URL=postgresql+psycopg://careerflow_user:your_password@localhost:5432/careerflow_test
```

Replace the example credentials with valid local values.

Never commit `.env` or database credentials.

### Initialize Databases

For newly created, empty databases:

```bash
DB_NAME=careerflow uv run alembic upgrade head
DB_NAME=careerflow_test uv run alembic upgrade head
DB_NAME=careerflow_migration_test uv run alembic upgrade head
```

Alembic is the primary schema initialization mechanism.
Do not execute the historical `database/schema.sql` before the initial migration.

Existing databases without Alembic revision tracking require schema reconciliation before stamping or upgrading.

### Create a Development User

Execute against the development database:

```sql
INSERT INTO users (email, password_hash, full_name)
VALUES (
    'developer@example.com',
    'authentication-disabled',
    'Development User'
)
ON CONFLICT (email) DO NOTHING;
```

Retrieve the user ID:

```sql
SELECT id
FROM users
WHERE email = 'developer@example.com';
```

Set `DEV_USER_ID` to the returned value.

Authentication is not yet implemented. The placeholder password hash is intended for local development only.

### Start the Application

```bash
uv run uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Database Migrations

Alembic manages schema evolution through version-controlled revisions.

```bash
# Apply migrations
uv run alembic upgrade head

# Inspect current revision
uv run alembic current

# View migration history
uv run alembic history

# Detect schema drift
uv run alembic check

# Generate a migration
uv run alembic revision --autogenerate -m "description"
```

Existing migrations cover the initial schema and the application priority column.

Migration tests verify upgrades, downgrades, schema reconstruction, constraints, and data preservation.

## Testing

### Run Tests

```bash
# Complete regression suite
uv run pytest -v

# Statement coverage
uv run pytest --cov=app --cov-report=term-missing

# Unit and non-PostgreSQL tests
uv run pytest --ignore=tests/integration -v

# PostgreSQL integration tests
uv run pytest tests/integration -v

# Transaction integration tests
uv run pytest tests/integration/test_transactions.py -v

# Migration tests
uv run pytest tests/integration/test_migrations.py -v
```

Integration tests require a configured `TEST_DATABASE_URL` and migrated test databases.

Run tests sequentially when using shared disposable databases.

### Transaction Testing

The transaction suite contains 29 collected test cases covering:

- Commit and rollback.
- Transaction visibility across Sessions.
- Transaction context managers.
- Recovery after integrity violations.
- Nested transactions and SAVEPOINTs.
- Application and company creation rollback.
- Status history rollback.
- Application deletion rollback.
- Atomic interview scheduling.
- Duplicate interview prevention.
- Request validation and ownership isolation.

Failure injection uses pytest monkeypatching to raise exceptions after real database operations.

Rollback is handled by the actual request dependency and verified through independent Sessions.

### SQL Constraint Tests

Run against a correctly seeded disposable database:

```bash
psql -X -h localhost -U careerflow_user \
    -d careerflow_test \
    -v ON_ERROR_STOP=1 \
    -f database/constraint_tests.sql
```

Review the individual PASS/FAIL results.

### Schema Consistency Checks

```bash
DB_NAME=careerflow uv run alembic check
DB_NAME=careerflow_test uv run alembic check
DB_NAME=careerflow_migration_test uv run alembic check
```

## Test Results

Latest reported local Python regression:

```text
279 passed in 7.51s
```

| Metric | Result |
|---|---:|
| Passing tests | 279 |
| Failed tests | 0 |
| Skipped tests | 0 |
| Migration test cases | 14 |
| Relationship test cases | 20 |
| Transaction test cases | 29 |
| Executable statements | 730 |
| Covered statements | 710 |
| Uncovered statements | 20 |
| Statement coverage | 97.26% |

### Coverage by Component

| Component | Coverage |
|---|---:|
| Database Session management | 100% |
| Dependency injection | 96% |
| ORM models | 100% |
| In-memory repositories | 100% |
| PostgreSQL application repository | 100% |
| PostgreSQL interview repository | 99% |
| Application router | 100% |
| Interview router | 83% |
| Application service | 100% |
| Interview service | 96% |
| **Overall** | **97.26%** |

### Day 11 — Final Verification

| Verification | Result |
|---|---:|
| Python regression tests | 279/279 passed |
| Transaction integration tests | 29/29 passed |
| Statement coverage | 97.26% |
| PostgreSQL constraint tests | 16/16 passed |
| Alembic schema consistency checks | 3/3 passed |
| Failed or skipped tests | 0 |
| Transaction experiments | 6/6 passed |
| New migrations required | None |

Day 11 is complete. All local verification checks passed.

[Day 11 implementation](https://github.com/mihirg42/CareerFlow/commit/325733182e7cc9737a1332c7ab72b2b249c6e8e6)

## Development Milestones

| Day | Milestone | Passing Tests |
|---|---|---:|
| 3 | Layered architecture | 123 |
| 4 | Dependency injection | 128 |
| 5 | Repository abstraction | 133 |
| 6 | PostgreSQL schema design | 133 |
| 7 | Interview management | 183 |
| 8 | SQLAlchemy persistence | 216 |
| 9 | Alembic migrations | 230 |
| 10 | ORM relationships and loading strategies | 250 |
| 11 | Atomic workflows and transaction testing | 279 |

## Current Limitations

- Authentication and authorization are not yet implemented.
- Requests use a configured development user.
- Concurrent status transitions require additional concurrency control.
- Application priority is not exposed through the API.
- Pagination, filtering, sorting, and search are pending.
- Database health monitoring is not implemented.
- The application is not yet production-ready.

## Roadmap

- [x] REST API development
- [x] Layered architecture
- [x] Dependency injection
- [x] Repository abstraction
- [x] PostgreSQL database design
- [x] SQLAlchemy persistence
- [x] Alembic migrations
- [x] ORM relationships and eager loading
- [x] Atomic transactions and failure injection
- [ ] Database indexing and query optimization
- [ ] Pagination, filtering, and sorting
- [ ] JWT authentication and authorization
- [ ] Concurrency control
- [ ] Redis caching
- [ ] Background jobs and interview reminders
- [ ] Structured logging and observability
- [ ] Docker containerization
- [ ] CI/CD with GitHub Actions
- [ ] React and TypeScript frontend
- [ ] Production deployment

## Author

**Mihir Gupta**

B.Tech, Electrical Engineering
Indian Institute of Technology Kanpur

[GitHub](https://github.com/mihirg42)

CareerFlow is being developed as part of a 90-day intensive Software Engineering, AI Engineering, and Machine Learning Engineering curriculum.