# CareerFlow

CareerFlow is a backend platform for managing job applications, tracking application progress, scheduling interviews, and maintaining application status history.

Built with FastAPI, PostgreSQL, SQLAlchemy, and Alembic, the project demonstrates practical software engineering principles, layered architecture, relational database design, transaction management, version-controlled schema migrations, and automated testing.

The project is being developed incrementally as part of a 90-day Software Engineering, AI Engineering, and Machine Learning Engineering curriculum.

## Project Status

| Metric | Result |
|---|---:|
| Development milestone | Day 10 — ORM relationships (implementation and verification in progress) |
| REST API endpoints | 14 |
| PostgreSQL application tables | 5 |
| PostgreSQL ENUM types | 3 |
| Alembic migration revisions | 2 |
| Passing Python tests (Day 9 baseline) | 230 |
| Day 10 relationship test cases (planned implementation) | 20 |
| Day 10 complete regression | Pending verification (target: 250+ passing tests) |
| Migration test cases (included in Python suite) | 14 |
| Failed Python tests | 0 |
| Statement coverage | 97% (rounded) |
| Covered statements | 676/697 |
| Database constraint tests | 16 passed |

The recorded numerical test baseline is from the Day 9 local run on macOS using Python 3.15.2. The learner subsequently confirmed completion of the Day 9 post-cleanup regression and schema consistency checks. Day 10 relationship mapping, mapper configuration, existing regression tests and the development database Alembic check have been reported passing; the corrected source and complete Day 10 implementation have not yet been reviewed together. The final relationship suite, measured loading experiment results and complete regression metrics remain pending. All Day 10 descriptions below specify the intended implementation; they do not claim that unverified changes have been committed or executed.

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
- Store application priority at the database level (not yet exposed through the REST API).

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
- Day 10: bidirectional ORM relationships and query-level eager loading of application companies.
- Day 10: lazy, joined, select-in and raise loading experiments with measured SQL statement counts.
- Timezone-aware datetime management using Asia/Kolkata.
- Version-controlled schema migrations using Alembic.
- Explicit PostgreSQL ENUM lifecycle management in migrations.
- Reproducible schema initialization and incremental schema upgrades.
- Database-level application priority validation and server-generated defaults.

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
- Automated database migration lifecycle tests.
- Day 10: relationship integration tests covering navigation, synchronization, deletion policies and query counts.
- Separate databases for development, repository integration testing, and destructive migration testing.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | REST API framework |
| Pydantic | Validation and serialization |
| PostgreSQL | Relational database |
| SQLAlchemy | Object-relational mapping |
| Alembic | Version-controlled database schema migrations |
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
    K[Alembic Migrations] --> H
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
- Bidirectional object relationships and foreign key synchronization (Day 10).
- Explicit relationship loading strategies and ORM cascade configuration (Day 10).
- Database-generated values.
- Query execution.

### Database Layer

PostgreSQL is responsible for durable data storage and relational integrity.

Alembic manages the database schema independently of the request lifecycle. Migration scripts describe schema changes, while SQLAlchemy metadata describes the current expected schema.

## Project Structure

```text
CareerFlow/
├── alembic/
│   ├── env.py
│   ├── script.py.mako
│   └── versions/
│       └── ... (date-based migration directories)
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
│   ├── day05_protocol.py
│   └── day10_loading_strategies.py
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
│       ├── test_session.py
│       ├── test_migrations.py
│       └── test_relationships.py
├── alembic.ini
├── .env.example
├── .gitignore
├── .python-version
├── pytest.ini
├── pyproject.toml
├── uv.lock
└── README.md
```

The Day 10 exercise and relationship test files shown above are the intended additions for this milestone.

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

Create a dedicated PostgreSQL role and databases using an administrative account. Execute the `CREATE DATABASE` statements outside an explicit transaction.

```sql
CREATE ROLE careerflow_user
WITH LOGIN PASSWORD 'replace_with_secure_password';

CREATE DATABASE careerflow
OWNER careerflow_user;

CREATE DATABASE careerflow_test
OWNER careerflow_user;

CREATE DATABASE careerflow_migration_test
OWNER careerflow_user;
```

| Database | Responsibility |
|---|---|
| `careerflow` | Development and persistent application data |
| `careerflow_test` | PostgreSQL repository and HTTP API integration tests |
| `careerflow_migration_test` | Disposable database for destructive migration lifecycle tests |

Never use a database containing valuable data for integration or migration tests.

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

### Initialize Fresh Databases

Alembic is the primary schema management mechanism. After configuring the environment, initialize newly created, empty databases:

```bash
DB_NAME=careerflow uv run alembic upgrade head
DB_NAME=careerflow_test uv run alembic upgrade head
DB_NAME=careerflow_migration_test uv run alembic upgrade head
```

The `DB_NAME` override selects the intended database while retaining the other configured connection parameters. The regular test database must match the host, port, and database in `TEST_DATABASE_URL`.

Do not run `database/schema.sql` before the initial Alembic migration. That script is retained as a historical reference for the initial schema, not as the current schema initialization mechanism.

For an existing database created before Alembic, follow the adoption procedure in the Database Migrations section instead of blindly applying the initial revision.

Optionally, load development seed data into a fresh development database:

```bash
psql -h localhost -U careerflow_user \
    -d careerflow \
    -v ON_ERROR_STOP=1 \
    -f database/seed.sql
```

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
| PATCH | `/interviews/{id}/status` | Update status | 200 |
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

The table above describes the existing API contract. Day 9 also introduces the `priority` column in the database and ORM model, with a default of 2 and allowed values from 1 to 3. It is not yet included in the API request or response schemas.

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

The server generates the application ID, initial status, and timestamps. PostgreSQL supplies the default priority for new application rows.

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

Alembic additionally maintains an `alembic_version` table for tracking applied migration revisions. It is not an application domain table.

### Database Scripts

| Script | Responsibility |
|---|---|
| schema.sql | Historical reference snapshot of initial tables, ENUM types and constraints |
| seed.sql | Sample development data |
| queries.sql | Relational SQL exercises |
| constraint_tests.sql | Automated database integrity tests |

The Alembic migration history is the primary source of truth for how to construct and evolve the database schema.

### Relational Integrity

PostgreSQL enforces:

- Primary key uniqueness.
- Foreign key relationships.
- Required fields.
- Unique user email addresses.
- Unique company names.
- Non-negative expected salaries.
- Application priority values between 1 and 3.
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

## Database Migrations

### Alembic Integration

Alembic provides version-controlled database schema changes. Migration scripts are stored under `alembic/versions/`, and `alembic/env.py` imports the application's SQLAlchemy `Base.metadata` and environment-based `get_database_url()` configuration.

The migration environment supports online migration execution and offline SQL generation. Type and server-default comparison are enabled. The configuration also enables named CHECK constraint comparison through the Alembic autogeneration plugin used by the project.

Migration files are organized in date-based subdirectories. Recursive revision discovery must remain enabled in `alembic.ini`:

```ini
recursive_version_locations = true
```

### Revision History

| Revision | Parent revision | Description |
|---|---|---|
| `8ef9ff3bc698` | None (base) | Initial CareerFlow schema |
| `1b175e72bdb1` | `8ef9ff3bc698` | Add application priority |

```mermaid
flowchart LR
    A[Base: no application schema] --> B[8ef9ff3bc698: Initial schema]
    B --> C[1b175e72bdb1: Application priority]
```

### Initial Schema Migration

The initial revision creates five application tables, three native PostgreSQL ENUM types, identity primary keys, foreign keys, named CHECK and UNIQUE constraints, and server-generated defaults.

PostgreSQL ENUM types are explicitly created before the dependent tables. The downgrade drops dependent tables before dropping the ENUM types, avoiding dependency errors.

The initial migration can recreate the database schema without relying on a manually executed SQL initialization script.

### Application Priority Migration

The second revision introduces a database-level application priority field.

| Property | Definition |
|---|---|
| Column | `applications.priority` |
| Type | INTEGER |
| Nullable | No |
| Server default | 2 |
| Named CHECK constraint | `chk_applications_priority` |
| Allowed values | 1, 2, 3 |

| Priority | Meaning |
|---:|---|
| 1 | Low |
| 2 | Medium |
| 3 | High |

The SQLAlchemy model defines the field as:

```python
priority: Mapped[int] = mapped_column(
    Integer,
    nullable=False,
    server_default=text("2"),
)
```

The database constraint is:

```sql
CONSTRAINT chk_applications_priority
CHECK (priority BETWEEN 1 AND 3)
```

The server default populates existing rows during the upgrade and applies to new inserts that omit the column. Existing application IDs and other column values are preserved.

The downgrade removes the CHECK constraint and the priority column. It preserves the other application fields, but any previously stored priority values are lost. Reapplying the migration restores the column with the default priority of 2; it does not recover deleted priority values.

### Common Migration Commands

Check the current revision:

```bash
uv run alembic current
```

Inspect migration history and available heads:

```bash
uv run alembic history --verbose
uv run alembic heads
```

Generate a candidate migration after modifying the ORM models:

```bash
uv run alembic revision --autogenerate -m "describe schema change"
```

Review generated scripts before execution. Autogeneration is not a substitute for reviewing PostgreSQL-specific objects, data transformations, defaults, constraint changes, and downgrade behavior.

Generate offline SQL from base to head without applying the migrations:

```bash
uv run alembic upgrade head --sql
```

Apply pending migrations:

```bash
uv run alembic upgrade head
```

Check for detectable differences between the database schema and the SQLAlchemy metadata:

```bash
uv run alembic check
```

`alembic check` does not repair a schema and does not guarantee that every kind of PostgreSQL schema difference is detected. A successful check indicates that the configured autogeneration process did not detect additional upgrade operations.

On a disposable migration database only, downgrade one revision:

```bash
DB_NAME=careerflow_migration_test uv run alembic downgrade -1
```

Remove the entire versioned application schema:

```bash
DB_NAME=careerflow_migration_test uv run alembic downgrade base
```

Reconstruct it:

```bash
DB_NAME=careerflow_migration_test uv run alembic upgrade head
```

**Warning:** Downgrades can destroy data. Never run destructive migration lifecycle exercises against the development database.

### Adopting an Existing Database

An existing database created from the original SQL schema must be reconciled with the initial migration before Alembic takes ownership of its revision history.

1. Back up the existing database and protect the backup from unauthorized access.
2. Reconstruct the initial revision in a separate, empty disposable database.
3. Compare the schema definitions of both databases, including constraints, ENUM types and defaults.
4. Resolve any structural differences after checking existing data against the intended constraints.
5. Record row counts and important data before adoption.
6. Stamp the initial revision only when the existing schema matches it.
7. Verify the revision and preserved data, then apply subsequent migrations.

Example backup command (adjust connection details as required):

```bash
pg_dump -h localhost -U careerflow_user \
    -d careerflow -Fc -f careerflow_before_alembic.dump
```

Once schema equivalence is confirmed:

```bash
DB_NAME=careerflow uv run alembic stamp 8ef9ff3bc698
DB_NAME=careerflow uv run alembic current
DB_NAME=careerflow uv run alembic upgrade head
DB_NAME=careerflow uv run alembic check
```

Stamping records the supplied revision in Alembic's version table without executing its schema operations. It must not be used to bypass an unapplied migration or conceal schema drift.

### Migration Validation Workflow

```mermaid
flowchart TD
    A[Modify SQLAlchemy metadata] --> B[Generate candidate migration]
    B --> C[Review upgrade and downgrade]
    C --> D[Apply in disposable database]
    D --> E[Verify constraints and data preservation]
    E --> F[Exercise downgrade and re-upgrade]
    F --> G[Run migration and regression tests]
    G --> H[Back up and upgrade development database]
    H --> I[Verify current revision and schema consistency]
```

The Day 9 migration lifecycle was manually exercised before automated migration tests were introduced.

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
- Typed `relationship()` attributes and `back_populates` (Day 10).

The ORM models describe the expected current PostgreSQL schema. Alembic migrations evolve the actual database schema to match those models.

### ORM Relationships (Day 10)

The five existing models are extended with eight bidirectional relationship attributes. Each relationship uses the existing foreign key; no additional database columns or migrations are needed.

| Parent model | Collection attribute | Child model | Scalar reference | Cardinality |
|---|---|---|---|---|
| User | `applications` | Application | `user` | One-to-many |
| Company | `applications` | Application | `company` | One-to-many |
| Application | `interviews` | Interview | `application` | One-to-many |
| Application | `status_history` | ApplicationStatusHistory | `application` | One-to-many |

Each child belongs to exactly one parent for its non-null foreign key. Each parent can have zero or more children. `Mapped[T]` describes the ORM attribute type; `mapped_column()` configures a physical column; `relationship()` configures object navigation and synchronization. `back_populates` links the two directions so that relationship assignments can synchronize the corresponding Python collections.

Example from the intended application mapping (other columns omitted):

```python
from typing import TYPE_CHECKING
from sqlalchemy import ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

if TYPE_CHECKING:
    from app.models.company import Company

# Inside Application:
company_id: Mapped[int] = mapped_column(
    Integer,
    ForeignKey("companies.id", name="fk_applications_company", ondelete="RESTRICT"),
    nullable=False,
)
company: Mapped["Company"] = relationship(back_populates="applications")
```

The corresponding Company collection is `Mapped[list["Application"]]`. String forward references and `TYPE_CHECKING` imports avoid circular runtime dependencies. The package initializer imports all five models at runtime so the declarative registry can resolve the relationship targets. Importing a model only for type checking does not register that model at runtime.

Verify mapper configuration explicitly:

```bash
uv run python -c "import app.models; from sqlalchemy.orm import configure_mappers; configure_mappers(); print('ORM mappings successful')"
```

### ORM Cascades and Database Cascades

The ORM's cascade rules and PostgreSQL foreign key actions are distinct mechanisms. They must agree with the existing relational policies.

| Parent collection | ORM cascade | `passive_deletes` | PostgreSQL action |
|---|---|---|---|
| `User.applications` | Default | `"all"` | RESTRICT |
| `Company.applications` | Default | `"all"` | RESTRICT |
| `Application.interviews` | `"all, delete-orphan"` | `True` | CASCADE |
| `Application.status_history` | `"all, delete-orphan"` | `True` | CASCADE |

For users and companies, `passive_deletes="all"` prevents ORM deletion of the parent from first attempting to null the dependent foreign keys. PostgreSQL can therefore reject a referenced parent deletion with the intended foreign key violation (`23503`), whether the collection is loaded or not.

For application-owned records, the configured ORM delete cascade handles loaded children when the parent is deleted; `passive_deletes=True` allows the database to cascade deletion of unloaded collections without fetching them first. The database foreign key also protects deletions issued directly through SQL. ORM cascades apply to unit-of-work operations such as `Session.delete()`; bulk SQL DELETE does not execute ORM relationship cascades.

`delete-orphan` additionally permits a child row to be deleted when removed from its owning collection and flushed. This is an explicit ownership-policy choice, not an automatic consequence of `ON DELETE CASCADE`. Do not remove status history or interview objects from collections inadvertently. The public API does not add a new history-deletion operation.

These settings do not alter the existing database constraints. Relationship-only changes should leave `alembic check` reporting no detectable new upgrade operations.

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

The Day 8–9 application repository uses an explicit JOIN between applications and companies:

```sql
SELECT applications.*, companies.name
FROM applications
INNER JOIN companies
    ON applications.company_id = companies.id
WHERE applications.user_id = :user_id
ORDER BY applications.id;
```

This already avoids issuing a separate company query for every application and prevents the N+1 query pattern in application collection retrieval. Day 10 changes the object-loading interface, not the fact that this query already avoids N+1.

### Relationship Loading Strategies (Day 10)

SQLAlchemy supports explicit per-query loading strategies through `Select.options()`.

| Strategy | SQL behavior | Typical usage |
|---|---|---|
| `lazyload()` | Retrieves related data when an unloaded attribute is accessed | Relationships that may not be needed |
| `joinedload()` | Retrieves related data using a JOIN in the parent query | Many-to-one relationships or small collections |
| `selectinload()` | Retrieves parents first, then related rows using batched `IN` queries | One-to-many collections |
| `raiseload()` | Raises on access to an unloaded relationship instead of lazily querying it | Detecting accidental relationship loads |

For example:

```python
from sqlalchemy import select
from sqlalchemy.orm import joinedload, selectinload, raiseload
from app.models import Application

# Many-to-one: each application has exactly one company.
applications = db.scalars(
    select(Application).options(joinedload(Application.company))
).all()

# One-to-many: parent rows and child rows are retrieved separately.
applications = db.scalars(
    select(Application).options(selectinload(Application.interviews))
).all()

# Joined collection loading: explicitly deduplicate parent identities.
applications = db.scalars(
    select(Application).options(joinedload(Application.interviews))
).unique().all()

# Fail fast on unintended relationship access.
applications = db.scalars(
    select(Application).options(
        joinedload(Application.company), raiseload("*")
    )
).all()
```

Joined eager loading uses an anonymous join intended for loading related objects; an explicit `join()` is useful for query composition, filtering and ordering on related tables. An explicit join does not by itself populate the ORM relationship. Joined collection loading requires `Result.unique()` (or `ScalarResult.unique()`) because a parent with multiple children appears in multiple SQL result rows. Uniquifying the Python result does not reduce the rows transmitted by PostgreSQL.

Select-in loading avoids repeated parent columns, but large parent result sets can require multiple child SELECT statements. Joined loading may transfer more data, even if it executes fewer SQL statements. `raiseload()` is a useful guard for attribute access, not an absolute prohibition on SQL required internally during a flush.

### N+1 Query Experiments

The Day 10 exercise is designed to be read-only:

```text
exercises/day10_loading_strategies.py
```

Run from the project root, using existing development seed data:

```bash
DB_NAME=careerflow uv run python -m exercises.day10_loading_strategies
```

Use a fresh Session for each experiment so the identity map does not carry loaded objects between measurements. Attach a `before_cursor_execute` listener to the Session's connection, count SELECT statements during the experiment and remove the listener in a `finally` block. Connection checkout and pool health checks occur before listener registration. The simple SELECT-prefix detector is appropriate for these queries; it is not a general SQL parser.

The N+1 pattern arises when one parent query is followed by additional queries during relationship access. For simple many-to-one loading, the identity map can reuse an already-loaded company object. Assuming references are retained and no expiration or other queries intervene, N applications sharing C companies can require 1+C SELECTs, not necessarily 1+N. Lazy loading N separate interview collections generally requires 1+N SELECTs.

| Experiment | Strategy | Related objects | Expected SELECTs for the original seed dataset | Actual SELECTs |
|---|---|---|---:|---|
| A | Lazy company | 5 distinct companies across 20 applications | 6 | Pending |
| B | Joined company | 5 distinct companies across 20 applications | 1 | Pending |
| C | Select-in interviews | 5 interviews across 20 applications | 2 | Pending |
| D | Joined interviews | 5 interviews across 20 applications | 1 | Pending |
| E | Raise company | 0; one application and expected exception | 1 | Pending |

The expected values are illustrative, based on the previously reported seed dataset and assuming all five companies are referenced, the data has not changed, and select-in loading uses a single batch. Record actual application counts, related-record counts and SELECT counts from the local run; do not present the illustrative values as measured results. A query-count reduction alone does not prove a runtime improvement.

### Relationship-Based Repository Queries

The Day 10 application repository refactor uses query-level `joinedload(Application.company, innerjoin=True)` for collection and single-record retrieval. The inner join is appropriate because `company_id` is a non-null foreign key. The repository continues to filter all application queries by the configured user ID and order collections by application ID.

```python
stmt = (
    select(Application)
    .options(joinedload(Application.company, innerjoin=True))
    .where(Application.user_id == self.user_id)
    .order_by(Application.id)
)
applications = self.db.scalars(stmt).all()
```

Response construction reads `application.company.name` while retaining the same dictionary keys, status values and IST timestamps. The previous explicit JOIN selected just the company name; the new joined eager loader normally loads the complete Company object. This is a consistency and object-navigation improvement, not a claim of fewer SELECTs than the previous collection query.

Creation and update resolve the Company through the existing PostgreSQL `INSERT ... ON CONFLICT DO NOTHING ... RETURNING` implementation and assign `application.company` (via the prepared data dictionary), rather than only setting `company_id`. The unit of work synchronizes the foreign key during flush. Changing only a foreign key can leave an already-loaded relationship stale until refresh or expiration.

After flushing a write, the scoped retrieval helper can execute an eager-loading query with `populate_existing=True` to refresh the scalar attributes and loaded company from the current transaction. Flush pending changes first; populating existing objects can overwrite unflushed state. This explicit post-write query replaces the previous refresh path and is not a claim that every write now uses fewer queries.

The repository continues to insert status history directly using its application foreign key, avoiding unnecessary loading of the whole history collection. The database uniqueness constraint and conflict-aware insertion remain authoritative for concurrent company creation. Repositories still flush without committing, preserving request-level transaction ownership.

The PostgreSQL interview repository retains its existing ownership-scoped `IN (SELECT ...)` queries: its response only needs `application_id`, not the full parent object. A relationship-based `.has()` predicate could produce a correlated EXISTS query, but no change is needed simply to use the new mapping. Compare execution plans in a later performance milestone.

No API endpoint, response schema, priority exposure or migration revision is introduced by this refactor.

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
- Alembic migration lifecycle tests.
- Day 10: ORM relationship navigation, cascade and loading strategy tests.

### Test Isolation

In-memory tests create fresh repositories for each test and override FastAPI dependencies.

PostgreSQL integration tests use:

- A dedicated `careerflow_test` database.
- A session-scoped SQLAlchemy Engine.
- Function-scoped Sessions.
- Fresh test records.
- Rollback during fixture teardown.
- Database table cleanup between tests.

Concurrent transaction tests use independent SQLAlchemy Sessions.

**Warning:** PostgreSQL integration fixtures truncate tables in the dedicated test database. Never configure the integration suite to use a development or production database containing valuable data.

Run the integration suite sequentially when using a shared test database.

### Migration Test Isolation

Migration tests are implemented in `tests/integration/test_migrations.py` and use the separate `careerflow_migration_test` database.

The migration fixtures:

- Override `DB_NAME` using pytest's `monkeypatch` fixture.
- Reuse the application's database URL configuration.
- Verify the configured and actual connected database name before destructive operations.
- Use a function-scoped SQLAlchemy Engine with `NullPool`.
- Reject unexpected revision states and unversioned CareerFlow schemas.
- Reset the migration schema before each test.
- Apply the initial or latest revision according to the test's requirements.
- Use raw SQL to insert historical-schema test records independently of the latest ORM model.
- Remove test data during teardown through a downgrade to base.

The revised teardown additionally upgrades the empty schema back to head, so the intended final state after a successful test run is a clean, fully migrated database. The learner subsequently confirmed the Day 9 final regression and schema checks after this adjustment; the Day 10 regression will verify the behavior again.

Because the migration tests execute destructive schema changes, do not run them concurrently against the same database or use a database containing valuable data.

### Migration Test Coverage

| Test category | Collected cases |
|---|---:|
| Initial table creation and revision tracking | 1 |
| Initial ENUM creation and labels | 1 |
| Downgrade to base removes application schema | 1 |
| Priority column type, default, nullability and constraint | 1 |
| Priority upgrade preserves existing application data | 1 |
| Valid and invalid priority values (parameterized) | 6 |
| Priority downgrade preserves original application fields | 1 |
| Priority migration reapplication | 1 |
| Full schema reconstruction and Alembic check | 1 |
| **Total** | **14** |

The nine migration test functions produce fourteen collected cases because the priority constraint test is parameterized.

The priority validation cases verify values 1, 2 and 3, rejected values 0 and 4 (SQLSTATE `23514`), and rejected NULL (SQLSTATE `23502`). They also verify that failed updates leave the existing priority unchanged.

### ORM Relationship Integration Tests (Day 10)

The Day 10 test implementation is intended for `tests/integration/test_relationships.py`. It reuses the existing `pg_db`, `pg_user`, `pg_app_repo`, `pg_int_repo`, application/interview payload and record fixtures. The regular dedicated `careerflow_test` database is used, not the destructive migration test database.

| Test category | Collected cases in supplied implementation |
|---|---:|
| Navigation in both directions across four relationship pairs | 8 |
| Empty interview collection | 1 |
| Bidirectional synchronization and persisted foreign key reassignment | 1 |
| Application deletion cascades interviews (loaded/unloaded) | 2 |
| Application deletion cascades status history (loaded/unloaded) | 2 |
| User deletion restricted (loaded/unloaded) | 2 |
| Company deletion restricted (loaded/unloaded) | 2 |
| Joined company query count | 1 |
| Select-in interview query count | 1 |
| **Total** | **20** |

The 16 test functions collect 20 cases because four deletion tests are parametrized to exercise both loaded and unloaded relationship collections. They check that unrelated records survive cascade deletion and that restricted deletes fail with the intended PostgreSQL foreign key SQLSTATE `23503` and named constraint.

Test setup flushes pending records and clears the identity map using `expunge_all()` before reloading ORM objects. This verifies navigation using database-backed state rather than merely testing relationships previously assigned in Python. Clearing the identity map does not commit or roll back the current transaction. Reusing the same Session permits visibility of uncommitted fixture records.

Expected integrity violations are isolated with `Session.begin_nested()` SAVEPOINTs. The exception must propagate through the nested transaction context manager before being caught by `pytest.raises`, allowing rollback to the savepoint and preserving the outer test transaction. Verify the parent and dependent records still exist after the rejected operation.

Query-count tests deliberately use distinct companies or separate interview collections, compare lazy and eager results, clear the identity map between measurements and scope the event listener to the measured connection. Expected assertions are four versus one SELECT for three distinct companies, and four versus two SELECTs for three application interview collections. They also verify the returned data, including an application with no interviews.

```bash
uv run pytest tests/integration/test_relationships.py -v
```

The expected result is 20 passing cases. Execution and final regression results are pending; the supplied test code has not yet been independently run or reviewed as committed source.

### Running the Tests

Run the existing non-PostgreSQL regression suite:

```bash
uv run pytest --ignore=tests/integration -v
```

Run migration lifecycle tests:

```bash
uv run pytest tests/integration/test_migrations.py -v
```

Run the Day 10 relationship integration tests:

```bash
uv run pytest tests/integration/test_relationships.py -v
```

Run PostgreSQL integration tests:

```bash
uv run pytest tests/integration -v
```

Run the complete suite:

```bash
uv run pytest -v
```

The regular PostgreSQL integration tests require a configured `TEST_DATABASE_URL`. Those tests are skipped if that variable is absent.

Migration tests use `DB_HOST`, `DB_PORT`, `DB_USER`, and `DB_PASSWORD` from the application's configuration, with `DB_NAME` overridden to `careerflow_migration_test`. The migration database must exist before running the tests.

Before running the full suite, ensure that the regular integration test database is at head:

```bash
DB_NAME=careerflow_test uv run alembic upgrade head
```

For existing unversioned test schemas, first follow the adoption procedure or recreate the schema only after confirming that the test data is disposable.

### Statement Coverage

```bash
uv run pytest --cov=app --cov-report=term-missing
```

Enforce the current unrounded coverage threshold (the reported Day 9 coverage rounds to 97%):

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

Initialize the required schema and seed records in an appropriate disposable database before running. The script requires application status history and interview records, including interviews belonging to multiple applications. For example, use the regular integration database after confirming it is disposable, upgrading it to head, and loading the seed data into an empty schema.

```bash
psql -X -h localhost -U careerflow_user \
    -d careerflow_test \
    -v ON_ERROR_STOP=1 \
    -f database/constraint_tests.sql
```

The script verifies database constraints using PostgreSQL exception handling and SQLSTATE codes. It runs in a transaction and ends with `ROLLBACK`, restoring the tested rows (sequence advancement is not necessarily rolled back).

Review its individual PASS/FAIL results and final summary; a successful process exit alone does not establish that every constraint assertion passed.

### Troubleshooting Database Locks

An unfinished transaction in another SQL session can hold locks that prevent a constraint test or migration from completing. Inspect blocking sessions from a separate database connection:

```sql
SELECT
    pid,
    datname,
    state,
    wait_event_type,
    wait_event,
    pg_blocking_pids(pid) AS blocking_pids,
    now() - xact_start AS transaction_duration,
    query
FROM pg_stat_activity
WHERE datname IN (
    'careerflow',
    'careerflow_test',
    'careerflow_migration_test'
)
AND pid <> pg_backend_pid();
```

If an earlier test transaction was left open, finish it with `ROLLBACK` in that session. Avoid terminating unrelated sessions or discarding uncommitted development work.

For bounded waiting, the SQL constraint test script can set transaction-local timeouts immediately after `BEGIN`:

```sql
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '30s';
```

A lock timeout is not an expected foreign key violation and must not be counted as a passing constraint test.

## Test Results

### Latest Python Test Run

```text
230 passed
```

| Metric | Result |
|---|---:|
| Passed | 230 |
| Failed | 0 |
| Migration test cases (included above) | 14 |
| Executable statements | 697 |
| Covered statements | 676 |
| Uncovered statements | 21 |
| Statement coverage | 97% (rounded) |

The numerical counts above are the reported Day 9 baseline. The learner subsequently confirmed final regression and all three schema consistency checks after the migration teardown adjustment. Day 10 final counts and coverage have not yet been supplied.

### Day 10 Verification Status

| Verification | Status / target |
|---|---|
| Mapper configuration | Learner-reported pass |
| Development database Alembic check (Task 10.1) | Learner-reported no new upgrade operations |
| Existing regression after mapping changes (Task 10.1) | Learner-reported pass; exact count and coverage not supplied |
| Corrected models and final repository source review | Pending |
| Loading experiments A–E | Actual counts pending |
| New relationship tests | Target: 20/20 passing |
| Complete Python regression | Target: 250+ passing, no skipped required integration tests |
| Application statement coverage | Target: at least 97% rounded |
| PostgreSQL constraint checks | Target: 16/16 passing |
| Final schema consistency | Target: all three databases, no new upgrade operations |

The target of 250 Python tests assumes the 230-test baseline plus 20 new relationship cases, with no other tests added or removed. These targets are not achieved metrics until the actual local run is recorded. Coverage percentages in the following component table remain the Day 9 baseline.

Run final verification:

```bash
uv run pytest --cov=app --cov-report=term-missing
DB_NAME=careerflow uv run alembic check
DB_NAME=careerflow_test uv run alembic check
DB_NAME=careerflow_migration_test uv run alembic check
```

Run the existing constraint test script in a correctly seeded disposable database as described above. Inspect PASS/FAIL counts. Ensure `TEST_DATABASE_URL` is configured and the full Python suite has not silently skipped required PostgreSQL tests. Do not reset a valuable database to obtain a clean test run.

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

The coverage figures represent application statement coverage (`--cov=app`), not exhaustive branch coverage or direct migration script coverage.

### PostgreSQL Constraint Testing

The reported Day 9 database constraint test run returned:

```text
16 passed
0 failed
```

These SQL constraint tests are separate from the 230 Python tests. The migration tests additionally exercise the new priority constraint.

### Testing Progress

| Milestone | Passing Python Tests |
|---|---:|
| Day 3 | 123 |
| Day 4 | 128 |
| Day 5 | 133 |
| Day 6 | 133 |
| Day 7 | 183 |
| Day 8 | 216 |
| Day 9 | 230 |
| Day 10 | Pending (target: 250+) |

Day 8 increased the passing Python test count by 33 and expanded coverage to the PostgreSQL persistence layer.

Day 9 added fourteen migration test cases, increasing the reported passing Python test count from 216 to 230 while maintaining 97% rounded application statement coverage.

## Development Milestones

| Day | Milestone |
|---|---|
| 3 | Layered architecture and application business logic |
| 4 | Dependency injection and dependency lifetimes |
| 5 | Repository abstraction and dependency inversion |
| 6 | PostgreSQL schema, seed data, and constraint tests |
| 7 | Interview management and cross-entity business rules |
| 8 | SQLAlchemy ORM and PostgreSQL persistence |
| 9 | Alembic migrations and schema lifecycle testing |
| 10 | ORM relationships, loading strategies and relationship integration tests (in progress) |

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
- Verified persistence across application server restarts locally.

### Day 9 Accomplishments

- Integrated Alembic with the application's SQLAlchemy models and database configuration.
- Enabled online and offline migrations, including type and server-default comparison.
- Configured recursive discovery of date-organized migration revisions.
- Implemented the initial database schema migration.
- Managed native PostgreSQL ENUM creation and deletion explicitly.
- Adopted the existing development database through schema reconciliation and revision stamping.
- Added an incremental migration for the application priority column, its default and CHECK constraint.
- Manually verified initial migration, incremental upgrades, downgrades, re-upgrades, and existing data preservation.
- Added nine migration test functions covering fourteen collected test cases.
- Separated destructive migration tests from regular integration tests and development data.
- Increased the reported passing Python test count from 216 to 230.
- Maintained 97% rounded application statement coverage.
- Re-ran all sixteen existing PostgreSQL constraint tests successfully.

The learner subsequently confirmed the final schema consistency recheck and post-cleanup regression run. Day 9 is officially completed.

### Day 10 Accomplishments — Implementation Scope

- Eight typed bidirectional relationship attributes across five existing models.
- Forward references, type-checking imports and declarative registry configuration.
- Coordination of ORM delete cascades with PostgreSQL CASCADE and RESTRICT policies.
- Lazy, joined, select-in and raise loading experiments with scoped SELECT counting.
- Identity-map-aware investigation of the N+1 query pattern.
- Joined eager loading of application companies and consistent response construction.
- Relationship assignment and foreign key synchronization on flush.
- Preservation of existing repository interfaces, ownership scoping, status history and shared transaction ownership.
- Retention of efficient interview repository queries without unnecessary parent loading.
- Sixteen relationship test functions with twenty intended collected cases, including loaded/unloaded cascade paths, savepoint-isolated restriction tests and query-count assertions.
- No schema migration required for ORM-only relationship configuration.

The relationship mapping and its initial local checks have been reported successful. The remaining code was supplied for implementation; final source review, experimental counts and regression execution remain pending. This milestone section describes the supplied implementation scope rather than claiming that Day 10 is officially closed.

## Current Limitations

- Authentication and authorization are not implemented.
- The API uses a configured development user.
- The application is intended for local development and is not yet production-ready.
- Application priority is currently available only at the database and ORM layers; it is not exposed through the API.
- Company uniqueness is based on exact-name matching.
- Concurrent application and interview status transitions require further concurrency-control considerations.
- Database-level modification timestamp automation is not implemented.
- Pagination, filtering, sorting, and search are not implemented.
- Repository contracts currently use Pydantic schemas and dictionaries.
- Basic ORM relationships and loading strategies are introduced in the Day 10 implementation; final integration verification remains pending. More advanced mappings and workload-specific performance tuning remain future work.
- Database health checks are not implemented.
- Background jobs and interview reminders are not implemented.
- Statement coverage does not guarantee exhaustive test coverage.
- Automated migration execution in CI/CD and production deployment has not yet been implemented.

## Planned Improvements

### Database and Persistence

- Further ORM relationship optimization after validating the Day 10 implementation.
- Advanced transaction management.
- Database isolation levels.
- Concurrency control.
- Indexing and query optimization.
- Pagination, filtering, and sorting.
- Expose and validate application priority through the API.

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
- Automated database migrations during controlled deployments.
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
- Version-controlled database schema evolution.
- Alembic metadata integration and revision history.
- Migration autogeneration and manual review.
- Online and offline migration execution.
- PostgreSQL ENUM lifecycle management.
- Safe adoption of existing databases through schema reconciliation and stamping.
- Database upgrade, downgrade, re-upgrade, and data preservation testing.
- Server defaults, named CHECK constraints, and schema drift detection.
- Database lock diagnosis and transaction cleanup.
- Typed bidirectional ORM relationships and circular import prevention.
- Lazy, joined, select-in and raise loading strategies.
- N+1 detection, identity map behavior and SQL execution-event counting.
- Collection result uniquification and relationship/foreign key synchronization.
- ORM cascade versus database cascade semantics.
- Savepoint-isolated integrity tests and loaded/unloaded deletion verification.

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
