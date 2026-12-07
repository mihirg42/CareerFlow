# CareerFlow

CareerFlow is a backend platform for managing job applications, tracking application progress, scheduling interviews, and maintaining application status history.

Built with FastAPI, PostgreSQL, and SQLAlchemy, the project demonstrates practical software engineering principles, layered architecture, relational database design, transaction management, and automated testing.

The project is being developed incrementally as part of a 90-day Software Engineering, AI Engineering, and Machine Learning Engineering curriculum.

## Project Status

| Metric | Result |
|---|---:|
| Development milestone | Day 8 — SQLAlchemy ORM |
| REST API endpoints | 14 |
| PostgreSQL tables | 5 |
| PostgreSQL ENUM types | 3 |
| Passing Python tests | 216 |
| Failed Python tests | 0 |
| Statement coverage | 97% |
| Covered statements | 675/696 |
| Test execution time | 1.58 seconds |
| Database constraint tests | 16 — last verified on Day 7 |

The latest local Python test run was performed on macOS using Python 3.15.2.

## Features

### Application Management

- Create, retrieve, update, and delete job applications.
- Track application statuses.
- Enforce valid application status transitions.
- Maintain application status history.
- Store company information, job URLs, expected salaries, and application notes.
- Generate application IDs using PostgreSQL identity columns.
- Automatically maintain timezone-aware timestamps.
- Scope application retrieval and modification to the configured user.

### Interview Management

- Create, retrieve, update, and delete interviews.
- Associate multiple interview rounds with an application.
- Track interview schedules, types, durations, and statuses.
- Store meeting URLs, interviewer information, and feedback.
- Enforce valid interview status transitions.
- Validate application eligibility before scheduling interviews.
- Prevent duplicate interview rounds.
- Prevent scheduling or rescheduling interviews in the past.
- Preserve historical interviews for feedback and status updates.
- Automatically delete associated interviews when an application is deleted.

### Database and Persistence

- PostgreSQL-backed persistent storage.
- SQLAlchemy declarative ORM models.
- Database-generated identity columns.
- PostgreSQL native ENUM types.
- Primary key, foreign key, UNIQUE, CHECK, and NOT NULL constraints.
- Normalized relational database schema.
- Concurrency-safe company deduplication using PostgreSQL `ON CONFLICT`.
- Automatic application status history recording.
- Database-level cascading deletion.
- JOIN-based application retrieval to avoid N+1 queries.
- Timezone-aware datetime management using Asia/Kolkata.

### Engineering Features

- RESTful API design.
- Pydantic request validation and response serialization.
- Layered architecture.
- Separation of concerns.
- Dependency inversion.
- Abstract repository interfaces.
- Interchangeable repository implementations.
- Constructor-based dependency injection.
- Request-scoped database Sessions.
- SQLAlchemy connection pooling.
- Shared transaction management.
- Automatic commit and rollback.
- Domain-specific exception handling.
- Repository-level user ownership filtering.
- Isolated automated testing.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | REST API framework |
| Pydantic | Validation and serialization |
| PostgreSQL | Relational database |
| SQLAlchemy | Object-relational mapping |
| Psycopg | PostgreSQL database driver |
| Uvicorn | ASGI server |
| ABC | Repository abstraction |
| python-dotenv | Environment configuration |
| pytest | Automated testing |
| pytest-cov | Statement coverage measurement |
| HTTPX | HTTP integration testing |
| SQL | Relational database operations |
| PL/pgSQL | Database constraint testing |
| uv | Dependency and environment management |
| Git and GitHub | Version control |

## Architecture

CareerFlow follows a layered architecture.

```mermaid
flowchart TD
    A[HTTP Client] --> B[FastAPI Router]
    B --> C[Service Layer]
    C --> D[Repository Interface]
    D --> E[PostgreSQL Repository]
    E --> F[SQLAlchemy Session]
    F --> G[SQLAlchemy Engine]
    G --> H[(PostgreSQL)]

    D --> I[In-Memory Repository]
    I --> J[Isolated Test Data]
```

### Router Layer

Responsible for:

- HTTP request handling.
- Dependency injection.
- Request validation.
- Response serialization.
- HTTP status codes.
- Translating domain exceptions into HTTP responses.

### Service Layer

Responsible for:

- Application business rules.
- Interview business rules.
- Status transition validation.
- Interview eligibility.
- Scheduling validation.
- Coordinating cross-entity operations.

The service layer depends on abstract repository interfaces rather than concrete database implementations.

### Repository Layer

Responsible for:

- Retrieving records.
- Creating records.
- Updating records.
- Deleting records.
- Translating persistence models into application-compatible dictionaries.
- Resolving company identities.
- Maintaining application status history.
- Enforcing repository-level ownership filtering.

Two repository implementations are available:

| Implementation | Usage |
|---|---|
| In-memory repositories | Isolated testing |
| PostgreSQL repositories | Persistent API storage |

### ORM Layer

SQLAlchemy ORM models map Python classes to PostgreSQL tables.

The ORM manages:

- SQL generation.
- Object persistence.
- Attribute change tracking.
- Identity mapping.
- Database-generated values.
- Query execution.

### Database Layer

PostgreSQL is responsible for durable data storage and relational integrity.

## Project Structure

```text
CareerFlow/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── dependencies.py
│   ├── exceptions.py
│   ├── db/
│   │   ├── __init__.py
│   │   ├── config.py
│   │   └── session.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── user.py
│   │   ├── company.py
│   │   ├── application.py
│   │   ├── application_status_history.py
│   │   └── interview.py
│   ├── routers/
│   │   ├── applications.py
│   │   └── interviews.py
│   ├── schemas/
│   │   ├── application.py
│   │   └── interview.py
│   ├── services/
│   │   ├── application_service.py
│   │   └── interview_service.py
│   └── repositories/
│       ├── base.py
│       ├── application_repository.py
│       ├── interview_repository.py
│       ├── postgres_application_repository.py
│       └── postgres_interview_repository.py
├── database/
│   ├── schema.sql
│   ├── seed.sql
│   ├── queries.sql
│   └── constraint_tests.sql
├── exercises/
│   └── day05_protocol.py
├── tests/
│   ├── conftest.py
│   ├── test_applications.py
│   ├── test_application_service.py
│   ├── test_application_repository.py
│   ├── test_interviews.py
│   ├── test_interview_service.py
│   ├── test_interview_repository.py
│   ├── test_dependencies.py
│   ├── test_repository_abstraction.py
│   └── integration/
│       ├── conftest.py
│       ├── test_postgres_application_repository.py
│       ├── test_postgres_interview_repository.py
│       ├── test_postgres_api.py
│       └── test_session.py
├── .env.example
├── .gitignore
├── .python-version
├── pytest.ini
├── pyproject.toml
├── uv.lock
└── README.md
```

## Getting Started

### Prerequisites

- Python compatible with `pyproject.toml`.
- PostgreSQL.
- uv package manager.
- Git.

### Installation

Clone the repository:

```bash
git clone https://github.com/mihirg42/CareerFlow.git
cd CareerFlow
```

Install dependencies:

```bash
uv sync
```

### PostgreSQL Setup

Create a dedicated PostgreSQL role and database using an administrative account.

```sql
CREATE ROLE careerflow_user
WITH LOGIN PASSWORD 'replace_with_secure_password';

CREATE DATABASE careerflow
OWNER careerflow_user;

CREATE DATABASE careerflow_test
OWNER careerflow_user;
```

Apply the database schema:

```bash
psql -h localhost -U careerflow_user \
    -d careerflow \
    -v ON_ERROR_STOP=1 \
    -f database/schema.sql
```

Initialize the isolated test database:

```bash
psql -h localhost -U careerflow_user \
    -d careerflow_test \
    -v ON_ERROR_STOP=1 \
    -f database/schema.sql
```

Optionally, load development seed data into the development database:

```bash
psql -h localhost -U careerflow_user \
    -d careerflow \
    -v ON_ERROR_STOP=1 \
    -f database/seed.sql
```

The schema initialization commands are intended for fresh databases.

For existing databases, apply the necessary schema changes separately. Updating `schema.sql` does not automatically update an existing database.

### Environment Configuration

Copy the example environment file:

```bash
cp .env.example .env
```

Configure the following variables:

```dotenv
DB_HOST=localhost
DB_PORT=5432
DB_NAME=careerflow
DB_USER=careerflow_user
DB_PASSWORD=your_password

DEV_USER_ID=1

TEST_DATABASE_URL=postgresql+psycopg://careerflow_user:your_password@localhost:5432/careerflow_test
```

Replace the example credentials and user ID with valid local values.

URL-encode reserved characters in the test database connection string when necessary.

Never commit `.env` or real database credentials.

### Development User

Authentication has not yet been implemented. The API temporarily operates using a configured development user.

If necessary, create a development user:

```sql
INSERT INTO users (
    email,
    password_hash,
    full_name
)
VALUES (
    'developer@example.com',
    'authentication-disabled',
    'Development User'
)
ON CONFLICT (email) DO NOTHING;
```

Retrieve the generated ID:

```sql
SELECT id
FROM users
WHERE email = 'developer@example.com';
```

Set `DEV_USER_ID` to the returned ID.

The placeholder password hash is for development only and must not be used for authentication.

### Running the Application

```bash
uv run uvicorn app.main:app --reload
```

The application is available at:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### Health Check

```http
GET /health
```

Response:

```json
{
    "status": "healthy"
}
```

The health endpoint verifies that the application is running. It does not currently verify database connectivity.

## API Endpoints

### Application Endpoints

| Method | Endpoint | Description | Success Code |
|---|---|---|---:|
| GET | `/applications` | Retrieve applications | 200 |
| GET | `/applications/{id}` | Retrieve application by ID | 200 |
| POST | `/applications` | Create application | 201 |
| PUT | `/applications/{id}` | Update application | 200 |
| PATCH | `/applications/{id}/status` | Update status | 200 |
| DELETE | `/applications/{id}` | Delete application and associated interviews | 204 |

### Interview Endpoints

| Method | Endpoint | Description | Success Code |
|---|---|---|---:|
| GET | `/interviews` | Retrieve interviews | 200 |
| GET | `/interviews/{id}` | Retrieve interview by ID | 200 |
| GET | `/applications/{id}/interviews` | Retrieve application interviews | 200 |
| POST | `/interviews` | Create interview | 201 |
| PUT | `/interviews/{id}` | Update interview | 200 |
| PATCH | `/interviews/{id}/status` | Update interview status | 200 |
| DELETE | `/interviews/{id}` | Delete interview | 204 |

### General Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Application health check |

### Error Responses

| Status Code | Description |
|---|---|
| 404 | Application or interview not found |
| 409 | Invalid status transition |
| 409 | Duplicate interview round |
| 409 | Application not eligible for interview |
| 422 | Request validation failure |
| 422 | Invalid interview schedule |

## Application Management

### Application Data Model

| Field | Type | Requirement |
|---|---|---|
| id | Integer | Database-generated |
| company_name | String | Required, non-blank |
| job_title | String | Required, non-blank |
| job_url | URL | Optional |
| status | Enum | Initially APPLIED |
| applied_date | Date | Required |
| salary_expected | Integer | Optional, non-negative |
| notes | String | Optional |
| created_at | Datetime | Database-generated |
| updated_at | Datetime | Maintained by repository |

Company names and job titles have a maximum length of 255 characters.

### Create an Application

```http
POST /applications
```

```json
{
    "company_name": "Microsoft",
    "job_title": "Backend Engineer",
    "job_url": "https://example.com/jobs/123",
    "applied_date": "2026-12-07",
    "salary_expected": 1500000,
    "notes": "Applied through company website"
}
```

The server generates the application ID, initial status, and timestamps.

### Application Status Workflow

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
    REJECTED --> [*]
    WITHDRAWN --> [*]
```

| Current Status | Allowed Next Statuses |
|---|---|
| APPLIED | SHORTLISTED, REJECTED, WITHDRAWN |
| SHORTLISTED | INTERVIEW, REJECTED, WITHDRAWN |
| INTERVIEW | OFFERED, REJECTED, WITHDRAWN |
| OFFERED | WITHDRAWN |
| REJECTED | None |
| WITHDRAWN | None |

Retaining the current status is permitted.

Both PUT and PATCH operations enforce valid status transitions.

### Application Status History

Every new application creates an initial history record.

Subsequent status changes create additional history records containing:

- Application ID.
- Previous status.
- New status.
- Timestamp of change.

Example:

| Application ID | Previous Status | New Status |
|---:|---|---|
| 101 | NULL | APPLIED |
| 101 | APPLIED | SHORTLISTED |
| 101 | SHORTLISTED | INTERVIEW |
| 101 | INTERVIEW | OFFERED |

Updates that do not change the status do not create redundant history entries.

Application changes and history insertions participate in the same database transaction.

## Interview Management

### Interview Data Model

| Field | Type | Requirement |
|---|---|---|
| id | Integer | Database-generated |
| application_id | Integer | Required, positive |
| round_number | Integer | Required, positive |
| interview_type | Enum | Required |
| scheduled_at | Datetime | Timezone-aware |
| duration_minutes | Integer | Required, positive |
| meeting_url | URL | Optional |
| interviewer_name | String | Optional |
| feedback | String | Optional |
| status | Enum | Initially SCHEDULED |
| created_at | Datetime | Database-generated |
| updated_at | Datetime | Maintained by repository |

The parent application ID is immutable after interview creation.

### Interview Types

- HR
- TECHNICAL
- MANAGERIAL
- SYSTEM_DESIGN
- OTHER

### Interview Status Workflow

```mermaid
stateDiagram-v2
    [*] --> SCHEDULED
    SCHEDULED --> COMPLETED
    SCHEDULED --> CANCELLED
    COMPLETED --> [*]
    CANCELLED --> [*]
```

COMPLETED and CANCELLED are terminal statuses.

Retaining the current status is permitted.

### Interview Business Rules

- The parent application must exist.
- New interviews can only be created for SHORTLISTED or INTERVIEW applications.
- Interview rounds must be unique within an application.
- New interviews cannot be scheduled in the past.
- Existing interviews cannot be rescheduled to a past datetime.
- Historical interview records can be updated without changing their scheduled datetime.
- Invalid status transitions are rejected.
- Deleting an application deletes its associated interviews.

## PostgreSQL Database

### Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ APPLICATIONS : owns
    COMPANIES ||--o{ APPLICATIONS : receives
    APPLICATIONS ||--o{ INTERVIEWS : contains
    APPLICATIONS ||--o{ APPLICATION_STATUS_HISTORY : tracks
```

### Database Tables

| Table | Responsibility |
|---|---|
| users | User identities |
| companies | Company information |
| applications | Job application records |
| application_status_history | Application status changes |
| interviews | Interview records |

### Database Scripts

| Script | Responsibility |
|---|---|
| schema.sql | Tables, ENUM types and constraints |
| seed.sql | Sample development data |
| queries.sql | Relational SQL exercises |
| constraint_tests.sql | Automated database integrity tests |

### Relational Integrity

PostgreSQL enforces:

- Primary key uniqueness.
- Foreign key relationships.
- Required fields.
- Unique user email addresses.
- Unique company names.
- Non-negative expected salaries.
- Positive interview round numbers.
- Positive interview durations.
- Unique interview rounds per application.
- Valid PostgreSQL ENUM values.
- Cascading deletion.

### Company Deduplication

Company names are protected by a named UNIQUE constraint:

```sql
CONSTRAINT uq_companies_name UNIQUE (name)
```

The PostgreSQL repository uses an atomic conflict-aware insertion:

```sql
INSERT INTO companies (name)
VALUES (:company_name)
ON CONFLICT ON CONSTRAINT uq_companies_name
DO NOTHING
RETURNING *;
```

If insertion succeeds, the new company is returned.

If a conflict occurs, the repository retrieves the existing company using a SELECT query.

This prevents concurrent transactions from creating duplicate companies with identical names under the current database configuration.

Company matching is currently exact and case-sensitive.

### Interview Round Uniqueness

```sql
CONSTRAINT uq_interviews_application_round
UNIQUE (application_id, round_number)
```

Service-level validation provides meaningful business errors.

Database-level enforcement protects data integrity even when concurrent requests bypass the initial service-level uniqueness check.

SQLAlchemy integrity errors associated with this constraint are translated into domain-specific duplicate interview round exceptions.

### Cascading Deletion

Deleting an application removes its associated:

- Interviews.
- Application status history.

Database foreign keys enforce this behavior through `ON DELETE CASCADE`.

Users and companies are preserved.

## SQLAlchemy Integration

### ORM Models

SQLAlchemy declarative models use:

- DeclarativeBase.
- Mapped type annotations.
- mapped_column.
- Identity.
- ForeignKey.
- UniqueConstraint.
- CheckConstraint.
- PostgreSQL ENUM types.
- Database-generated default values.
- Timezone-aware datetime columns.

The ORM models map to the existing PostgreSQL schema.

### Engine and Session Management

The SQLAlchemy Engine is initialized once per application process and manages the database connection pool.

A separate SQLAlchemy Session is created for each database-backed HTTP request.

| Component | Lifetime |
|---|---|
| Engine | Application process |
| Session factory | Application process |
| Session | HTTP request |
| Repository | HTTP request |
| Service | HTTP request |
| Database records | Persistent |

Sessions are not shared across concurrent requests.

### Transaction Management

Both PostgreSQL repositories participating in a request receive the same SQLAlchemy Session through FastAPI dependency injection.

```mermaid
flowchart TD
    A[HTTP Request] --> B[Create Session]
    B --> C[Resolve Dependencies]
    C --> D[Service Operations]
    D --> E[Repository Operations]
    E --> F{Operation Successful?}
    F -->|Yes| G[Commit Transaction]
    F -->|No| H[Rollback Transaction]
    G --> I[Close Session]
    H --> I
    I --> J[HTTP Response]
```

The database dependency owns transaction finalization.

Repositories execute queries and flush pending changes but do not independently commit transactions.

This allows multiple operations to succeed or fail together.

The dependency uses function scope so transaction finalization occurs before the HTTP response is sent.

### ORM Operations

| Operation | Purpose |
|---|---|
| `add()` | Register a new ORM object |
| `flush()` | Synchronize pending changes with the database |
| `refresh()` | Reload object attributes |
| `commit()` | Finalize the current transaction |
| `rollback()` | Undo uncommitted transaction changes |
| `close()` | Release Session resources |

### Query Optimization

Application retrieval uses an explicit JOIN between applications and companies.

```sql
SELECT applications.*, companies.name
FROM applications
INNER JOIN companies
    ON applications.company_id = companies.id
WHERE applications.user_id = :user_id
ORDER BY applications.id;
```

This avoids issuing a separate company query for every application and prevents the N+1 query pattern in application collection retrieval.

### Dependency Injection

Services depend on abstract repositories:

```python
class ApplicationService:
    def __init__(
        self,
        repository: BaseApplicationRepository,
        interview_repository: BaseInterviewRepository,
    ):
        self.repository = repository
        self.interview_repository = interview_repository
```

FastAPI resolves the concrete PostgreSQL repository dependencies.

During testing, these dependencies can be overridden with isolated in-memory repositories.

This preserves service-layer independence from the persistence mechanism.

## Automated Testing

CareerFlow includes:

- Repository tests.
- Service tests.
- HTTP API integration tests.
- Dependency injection tests.
- Repository abstraction tests.
- PostgreSQL repository integration tests.
- Database transaction tests.
- Persistence tests.
- User isolation tests.
- Concurrent company creation tests.
- PostgreSQL constraint tests.

### Test Isolation

In-memory tests create fresh repositories for each test and override FastAPI dependencies.

PostgreSQL integration tests use:

- A dedicated test database.
- A session-scoped SQLAlchemy Engine.
- Function-scoped Sessions.
- Fresh test records.
- Rollback during fixture teardown.
- Database table cleanup between tests.

Concurrent transaction tests use independent SQLAlchemy Sessions.

**Warning:** PostgreSQL integration fixtures truncate tables in the dedicated test database. Never configure the integration suite to use a development or production database containing valuable data.

Run the integration suite sequentially when using a shared test database.

### Running the Tests

Run the existing non-PostgreSQL regression suite:

```bash
uv run pytest --ignore=tests/integration -v
```

Run PostgreSQL integration tests:

```bash
uv run pytest tests/integration -v
```

Run the complete suite:

```bash
uv run pytest -v
```

The PostgreSQL integration tests require a configured `TEST_DATABASE_URL`. Tests requiring a PostgreSQL connection are skipped if that variable is absent.

### Statement Coverage

```bash
uv run pytest --cov=app --cov-report=term-missing
```

Enforce the current coverage target:

```bash
uv run pytest --cov=app \
    --cov-report=term-missing \
    --cov-fail-under=96
```

Generate an HTML coverage report:

```bash
uv run pytest --cov=app --cov-report=html
```

Open:

```text
htmlcov/index.html
```

### PostgreSQL Constraint Tests

Initialize the required schema and seed records in an appropriate database before running:

```bash
psql -X -h localhost -U careerflow_user \
    -d careerflow \
    -v ON_ERROR_STOP=1 \
    -f database/constraint_tests.sql
```

The script verifies database constraints using PostgreSQL exception handling and SQLSTATE codes.

Review its individual PASS/FAIL results and final summary.

## Test Results

### Latest Python Test Run

```text
216 passed in 1.58s
```

| Metric | Result |
|---|---:|
| Passed | 216 |
| Failed | 0 |
| Executable statements | 696 |
| Covered statements | 675 |
| Uncovered statements | 21 |
| Statement coverage | 97% |

### Coverage by Component

| Component | Coverage |
|---|---:|
| Database configuration | 91% |
| Session management | 100% |
| Dependency injection | 96% |
| ORM models | 100% |
| Application repository — in-memory | 100% |
| Interview repository — in-memory | 100% |
| Application repository — PostgreSQL | 99% |
| Interview repository — PostgreSQL | 99% |
| Application router | 100% |
| Interview router | 80% |
| Application schemas | 97% |
| Interview schemas | 100% |
| Application service | 100% |
| Interview service | 95% |
| **Overall** | **97%** |

The coverage figures represent statement coverage, not exhaustive branch coverage.

### PostgreSQL Constraint Testing

The latest recorded Day 7 database constraint test run reported:

```text
16 passed
0 failed
```

Re-verification against the Day 8 schema is pending.

### Testing Progress

| Milestone | Passing Python Tests |
|---|---:|
| Day 3 | 123 |
| Day 4 | 128 |
| Day 5 | 133 |
| Day 6 | 133 |
| Day 7 | 183 |
| Day 8 | 216 |

Day 8 increased the passing Python test count by 33 and expanded coverage to the PostgreSQL persistence layer.

## Development Milestones

| Day | Milestone |
|---|---|
| 3 | Layered architecture and application business logic |
| 4 | Dependency injection and dependency lifetimes |
| 5 | Repository abstraction and dependency inversion |
| 6 | PostgreSQL schema, seed data, and constraint tests |
| 7 | Interview management and cross-entity business rules |
| 8 | SQLAlchemy ORM and PostgreSQL persistence |

### Day 8 Accomplishments

- Configured the SQLAlchemy Engine and Session factory.
- Implemented five declarative ORM models.
- Implemented PostgreSQL-backed application and interview repositories.
- Connected PostgreSQL repositories to the FastAPI dependency system.
- Introduced request-scoped Sessions and repositories.
- Implemented shared transaction ownership.
- Added automatic commit and rollback.
- Implemented concurrency-safe company deduplication.
- Added automatic application status history recording.
- Introduced repository-level user ownership filtering.
- Aligned application field validation with database constraints.
- Preserved in-memory repository implementations for testing.
- Added PostgreSQL integration and persistence tests.
- Updated existing dependency tests.
- Increased passing Python tests from 183 to 216.
- Increased statement coverage from 96% to 97%.

## Current Limitations

- Authentication and authorization are not implemented.
- The API uses a configured development user.
- The application is intended for local development and is not yet production-ready.
- Database migrations are not yet managed through Alembic.
- Company uniqueness is based on exact-name matching.
- Concurrent application and interview status transitions require further concurrency-control considerations.
- Database-level modification timestamp automation is not implemented.
- Pagination, filtering, sorting, and search are not implemented.
- Repository contracts currently use Pydantic schemas and dictionaries.
- Advanced ORM relationships and loading strategies have not yet been introduced.
- Database health checks are not implemented.
- Background jobs and interview reminders are not implemented.
- Statement coverage does not guarantee exhaustive test coverage.
- Server-restart persistence verification remains pending.

## Planned Improvements

### Database and Persistence

- Alembic database migrations.
- SQLAlchemy ORM relationships.
- Advanced transaction management.
- Database isolation levels.
- Concurrency control.
- Indexing and query optimization.
- Pagination, filtering, and sorting.

### Backend Engineering

- JWT-based authentication.
- Secure password hashing.
- User authorization.
- API security.
- Structured logging.
- Redis caching.
- Background jobs.
- Asynchronous processing.
- Interview reminders.
- Idempotent operations.

### Frontend Engineering

- React frontend.
- TypeScript integration.
- Application management dashboard.
- Interview scheduling interface.
- Application status tracking.
- Search and filtering.
- Interview history and feedback interface.

### DevOps

- Docker containerization.
- CI/CD using GitHub Actions.
- Automated database migrations.
- Application observability.
- Performance testing.
- Production deployment.

## Learning Objectives

The project demonstrates practical backend software engineering concepts, including:

- REST API design.
- HTTP request and response handling.
- Pydantic schema validation.
- Object-oriented programming.
- Abstract Base Classes.
- Structural typing.
- Layered architecture.
- Separation of concerns.
- Dependency injection.
- Dependency inversion.
- Repository patterns.
- Domain-specific exception handling.
- Relational database modeling.
- SQL joins and aggregations.
- Database normalization.
- Object-relational mapping.
- Identity maps.
- ORM dirty tracking.
- SQLAlchemy Session management.
- Connection pooling.
- Transaction management.
- Atomic database operations.
- Concurrency-safe insertion.
- Cascading deletion.
- API integration testing.
- Database integration testing.
- Test isolation.
- Statement coverage measurement.
- Environment-based configuration.

A standalone Python Protocol exercise is also available at:

```text
exercises/day05_protocol.py
```

Run it using:

```bash
uv run python exercises/day05_protocol.py
```

## Author

**Mihir Gupta**

B.Tech, Electrical Engineering
Indian Institute of Technology Kanpur

[GitHub Profile](https://github.com/mihirg42)