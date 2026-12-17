# CareerFlow

CareerFlow is a RESTful backend platform for managing job applications, tracking application progress, and scheduling interviews.

Built with FastAPI, PostgreSQL, SQLAlchemy, and Alembic, it demonstrates layered architecture, dependency injection, relational database design, atomic transactions, query optimization, schema migrations, and automated testing.

## Project Status

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-299%20passed-brightgreen)
![Coverage](https://img.shields.io/static/v1?label=Coverage&message=97.26%25&color=brightgreen)

| Metric | Result |
|---|---:|
| Development milestone | Day 12 — Database indexing and query optimization (local technical verification complete) |
| REST API endpoints | 15 |
| Database tables | 5 |
| PostgreSQL ENUM types | 3 |
| Alembic migrations | 3 |
| PostgreSQL indexes | 13 (including Alembic version index) |
| Passing Python tests | 299 |
| Statement coverage | 97.26% |
| Failed or skipped tests | 0 |
| SQL constraint tests | 16/16 passed |
| Alembic consistency checks | 3/3 passed |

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
- Workload-oriented B-tree indexes and execution-plan benchmarking.
- Unit, API, database, migration, transaction, and index integration tests.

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
├── exercises/
│   ├── day11_transactions.py
│   ├── day12_indexes.sql
│   └── day12_index_results.md
├── tests/
│   └── integration/
│       ├── test_transactions.py
│       ├── test_indexes.py
│       ├── test_migrations.py
│       └── ...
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
| 422 | Invalid request, non-positive scheduling application ID, or interview schedule |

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

Actual status changes automatically create history records. Retaining the current status does not create redundant history.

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

The database dependency owns transaction completion. Services and repositories do not commit independently.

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

PostgreSQL transactions provide ACID guarantees: atomicity, consistency, isolation, and durability under the configured database settings.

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
POST /applications/{app_id}/schedule-interview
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

1. Validate the positive application ID, ownership, and eligibility.
2. Validate the interview schedule and round number.
3. Create the interview.
4. Transition SHORTLISTED applications to INTERVIEW.
5. Record application status history when the status changes.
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

If any operation fails, all uncommitted changes are rolled back. Applications already in INTERVIEW can receive additional rounds without redundant status history.

The existing `POST /interviews` endpoint retains its original behaviour and does not automatically update application status.

Day 12 adds FastAPI path validation using `Annotated[int, Path(gt=0)]`. Zero, negative, and non-integer scheduling application IDs return HTTP 422.

## ORM Relationships and Query Optimization

SQLAlchemy models define typed, bidirectional relationships between users, companies, applications, interviews, and status history. The application repository uses joined eager loading for company retrieval.

Loading strategy experiments were conducted using 21 applications, four distinct companies, and five interview records.

| Loading Strategy | Observed SELECT Queries |
|---|---:|
| Lazy company loading | 5 |
| Joined company loading | 1 |
| Select-in interview loading | 2 |
| Joined interview loading | 1 |
| Raise loading experiment | 1 |

These measurements demonstrate query-count differences rather than execution-time improvements.

## Database Indexing and Benchmarks

Day 12 adds four non-unique PostgreSQL B-tree indexes through SQLAlchemy metadata and Alembic revision `7b71f9b5c51a`.

| Index | Columns | Purpose |
|---|---|---|
| `ix_applications_user_id_id` | `(user_id, id)` | User-scoped listing in ID order |
| `ix_applications_user_id_status` | `(user_id, status)` | User-scoped status filtering planned for a subsequent milestone |
| `ix_applications_company_id` | `(company_id)` | Company lookup and referencing foreign key checks |
| `ix_application_status_history_application_id` | `(application_id)` | History retrieval and cascading deletion |

The existing unique interview index on `(application_id, round_number)` supports application-scoped interview lookups. A standalone `user_id` index and additional chronological interview indexes are deferred until workload measurements justify them.

### Benchmark Setup

- 100,000 synthetic application records in a temporary table.
- 1,000 users, 100 companies, and all six application statuses.
- Deterministic applied dates across 2025 and varied salary values.
- `EXPLAIN (ANALYZE, BUFFERS)` for actual plans and execution measurements.
- Dedicated `careerflow_test` database and a single connection.

### Observed PostgreSQL Performance

| Experiment | Before (ms) | After (ms) | Observed result |
|---|---:|---:|---|
| A — Indexed user lookup | 14.558 | 0.138 | Sequential scan replaced by bitmap scan; 99.05% lower execution time |
| C — User and WITHDRAWN status | 0.097 | 0.048 | Composite index reduces heap blocks from 100 to 34; 50.52% lower execution time |
| D — Ordered top 10 | 0.118 | 0.045 | Composite date index removes explicit sort; 61.86% lower execution time |
| E — Indexed-column retrieval | 0.052 | 0.015 | VACUUM enables index-only scan with zero heap fetches; 71.15% lower execution time |
| F — Insert 10,000 rows | 8.738 | 30.486 | Four additional benchmark indexes increase INSERT execution time by 248.89% |

Experiment B returned 100 rows using a bitmap scan (0.052 ms) and 90,000 rows using a sequential scan (13.854 ms). This demonstrates selectivity-dependent plan selection, not a speedup between equivalent queries.

In Experiment F, index storage increased from 2,208 kB to 6,480 kB. The four experimental secondary indexes differ from the four deployed CareerFlow indexes. The INSERT benchmark excludes commit latency.

### Benchmark Limitations

These are single-run local observations, not five-run medians or production latency guarantees. The synthetic dataset correlates user ID and status. Experiment C's reversed-column configuration used `APPLIED` rather than `WITHDRAWN`, so its timing is not directly comparable with configurations 1 and 2. Consistent predicates and repeated trials are required for rigorous comparisons.

Run from the project root:

```bash
psql -X -h localhost -U careerflow_user -d careerflow_test \
    -v ON_ERROR_STOP=1 -f exercises/day12_indexes.sql
```

Detailed measurements: [Day 12 index results](exercises/day12_index_results.md).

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

Create a PostgreSQL role and three separate databases using an administrative account. Run CREATE DATABASE statements outside an explicit transaction.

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
| `careerflow_test` | Integration, transaction, and index testing |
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

Replace example credentials with valid local values. URL-encode reserved characters in the test connection URL as necessary. Never commit `.env` or database credentials.

### Initialize Databases

For newly created, empty databases:

```bash
DB_NAME=careerflow uv run alembic upgrade head
DB_NAME=careerflow_test uv run alembic upgrade head
DB_NAME=careerflow_migration_test uv run alembic upgrade head
```

Alembic is the primary schema initialization mechanism. Do not execute the historical `database/schema.sql` before the initial migration. Existing databases without Alembic revision tracking require schema reconciliation before stamping or upgrading.

### Create a Development User

Execute against the development database:

```sql
INSERT INTO users (email, password_hash, full_name)
VALUES ('developer@example.com', 'authentication-disabled', 'Development User')
ON CONFLICT (email) DO NOTHING;
```

Retrieve the user ID:

```sql
SELECT id FROM users WHERE email = 'developer@example.com';
```

Set `DEV_USER_ID` to the returned value. Authentication is not yet implemented; the placeholder password hash is for local development only.

### Start the Application

```bash
uv run uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Database Migrations

| Revision | Purpose |
|---|---|
| `8ef9ff3bc698` | Initial database schema |
| `1b175e72bdb1` | Application priority column |
| `7b71f9b5c51a` | Four query optimization indexes (current head) |

```bash
uv run alembic upgrade head
uv run alembic current
uv run alembic history
uv run alembic check
uv run alembic revision --autogenerate -m "description"
```

Migration tests verify upgrades, downgrades, schema reconstruction, constraints, index definitions, and preservation of existing data.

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

# Index integration tests
uv run pytest tests/integration/test_indexes.py -v

# Migration tests
uv run pytest tests/integration/test_migrations.py -v
```

Integration tests require a configured `TEST_DATABASE_URL` and migrated test databases. Run tests sequentially when using shared disposable databases.

### Transaction Testing

The transaction suite contains 29 collected test cases covering commit and rollback, cross-Session visibility, context managers, integrity-error recovery, SAVEPOINTs, application/company creation rollback, status history rollback, application deletion rollback, atomic scheduling, duplicate rounds, request validation, and ownership isolation.

Failure injection uses pytest monkeypatching to raise exceptions after real database operations. Rollback is handled by the actual request dependency and verified through independent Sessions.

### Index and Migration Testing

Day 12 adds 16 index integration cases and four migration cases, covering index existence, column order, non-unique B-tree definitions, existing constraints, absence of a redundant standalone user index, repository correctness, and invalid scheduling path IDs. Migration tests exercise index upgrade, downgrade, re-upgrade, metadata consistency, and data preservation across all five application tables.

The tests do not require a specific planner scan type or enforce fragile execution-time thresholds.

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

Latest reported local Python regression: **299 passed, zero failures or skips.**

| Metric | Result |
|---|---:|
| Passing tests | 299 |
| Failed tests | 0 |
| Skipped tests | 0 |
| Migration test cases | 18 |
| Relationship test cases | 20 |
| Transaction test cases | 29 |
| Index integration test cases | 16 |
| Executable statements | 731 |
| Covered statements | 711 |
| Uncovered statements | 20 |
| Statement coverage | 97.26% |

Test category counts are included in the overall total, not additional tests.

### Coverage by Component

| Component | Coverage |
|---|---:|
| Database configuration | 91% |
| Database Session management | 100% |
| Dependency injection | 96% |
| ORM models | 100% |
| In-memory repositories | 100% |
| PostgreSQL application repository | 100% |
| PostgreSQL interview repository | 99% |
| Application router | 100% |
| Interview router | 83% |
| Application schemas | 97% |
| Interview schemas | 100% |
| Application service | 100% |
| Interview service | 96% |
| **Overall** | **97.26%** |

### Day 11 — Final Verification

Day 11 established 279 passing Python tests, 29 transaction test cases, 97.26% statement coverage, 16/16 SQL constraint tests, 3/3 Alembic checks, and six successful transaction experiments.

[Day 11 implementation](https://github.com/mihirg42/CareerFlow/commit/914ada971ae4a57056253be9b9eb9e5daf995d00)

### Day 12 — Local Technical Verification

| Verification | Result |
|---|---:|
| Python regression | 299/299 passed |
| New index and migration tests | 20/20 passed |
| SQL constraint tests | 16/16 passed |
| Alembic consistency checks | 3/3 passed |
| Failed or skipped tests | 0 |
| New indexes | 4 |
| Statement coverage | 711/731 (97.26%) |

Results are developer-reported local verification. Runtime tests have not been independently reproduced. Repeated benchmark trials with consistent predicates and final source review remain pending.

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
| 12 | Database indexing and query optimization | 299 (local verification) |

## Current Limitations

- Authentication and authorization are not yet implemented.
- Requests use a configured development user.
- Concurrent status transitions require additional concurrency control.
- Application priority is not exposed through the API.
- Pagination, filtering, sorting, and search are pending.
- Benchmark results are synthetic single-run observations, not production performance guarantees.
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
- [x] Database indexing and query optimization (local implementation)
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
