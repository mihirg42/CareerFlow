
# CareerFlow

CareerFlow is a job application and interview management platform
built using FastAPI and Python. It enables users to manage job
applications, track application progress, schedule interviews,
and enforce application and interview status workflows.

The project is being developed incrementally as part of a
90-day Software Engineering, AI Engineering, and Machine
Learning Engineering curriculum.

## Features

### Application Management

- Create, retrieve, update, and delete job applications.
- Track application statuses.
- Enforce valid application status transitions.
- Store company names, job titles, job URLs, expected salaries,
  and application notes.
- Generate unique application IDs automatically.
- Maintain timezone-aware creation and modification timestamps.

### Interview Management

- Create, retrieve, update, and delete interviews.
- Associate multiple interview rounds with an application.
- Track interview schedules, types, and durations.
- Store meeting URLs, interviewer names, and feedback.
- Enforce valid interview status transitions.
- Prevent duplicate interview rounds within an application.
- Validate application eligibility before scheduling interviews.
- Prevent scheduling or rescheduling interviews in the past.
- Preserve historical interviews for feedback and status updates.
- Automatically delete associated interviews when an application
  is deleted.

### Engineering Features

- RESTful API design.
- Request validation using Pydantic.
- Layered architecture with separation of concerns.
- Constructor-based dependency injection.
- FastAPI dependency providers and nested dependencies.
- Configurable dependency lifetimes.
- Repository abstraction using Abstract Base Classes.
- Dependency Inversion Principle.
- Interchangeable repository implementations.
- Domain-specific exception handling.
- Isolated automated testing.
- PostgreSQL relational schema and constraint validation.
- Timezone-aware datetime management using Indian Standard Time.

## Current Project Status

| Metric | Result |
| --- | ---: |
| Development milestone | Day 7 |
| REST API endpoints | 14 |
| PostgreSQL tables | 5 |
| PostgreSQL ENUM types | 3 |
| Passing Python tests | 183 |
| Statement coverage | 96% |
| Passing database constraint tests | 16 |
| Database seed records | 78 |

The REST API currently uses in-memory repositories.

The PostgreSQL schema, seed data, queries, and constraint tests
operate independently of the API.

SQLAlchemy integration is planned for the next development
milestone.

## Technology Stack

| Technology | Purpose |
| --- | --- |
| Python | Backend programming language |
| FastAPI | REST API framework |
| Pydantic | Data validation and serialization |
| Uvicorn | ASGI server |
| ABC | Repository abstraction |
| PostgreSQL | Relational database |
| SQL | Schema definition, queries, and constraints |
| PL/pgSQL | Automated database constraint testing |
| pytest | Automated testing |
| pytest-cov | Code coverage measurement |
| HTTPX | HTTP integration testing |
| uv | Dependency and environment management |
| Git | Version control |
| GitHub | Source code hosting |

## Project Structure

    careerflow/
    ├── app/
    │   ├── __init__.py
    │   ├── main.py
    │   ├── dependencies.py
    │   ├── exceptions.py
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
    │       └── interview_repository.py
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
    │   └── test_repository_abstraction.py
    ├── .gitignore
    ├── .python-version
    ├── pytest.ini
    ├── pyproject.toml
    ├── uv.lock
    └── README.md

## Getting Started

### Prerequisites

- Python compatible with the project's pyproject.toml.
- uv package manager.
- Git.
- PostgreSQL for standalone database exercises.

### Installation

Clone the repository:

```bash
git clone https://github.com/mihirg42/CareerFlow.git
cd CareerFlow
```

Install the dependencies:

```bash
uv sync
```

### Running the Application

Start the FastAPI development server:

```bash
uv run uvicorn app.main:app --reload
```

The application will be available at:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

### Health Check

```http
GET /health
```

Expected response:

```json
{
    "status": "healthy"
}
```

The health endpoint confirms that the API is running.

It does not currently perform a database connectivity check.

## API Endpoints

### General

| Method | Endpoint | Description | Success Code |
| --- | --- | --- | --- |
| GET | `/health` | Application health check | 200 |

### Application Endpoints

| Method | Endpoint | Description | Success Code |
| --- | --- | --- | --- |
| GET | `/applications` | Retrieve all applications | 200 |
| GET | `/applications/{id}` | Retrieve an application | 200 |
| POST | `/applications` | Create an application | 201 |
| PUT | `/applications/{id}` | Replace application details | 200 |
| PATCH | `/applications/{id}/status` | Update application status | 200 |
| DELETE | `/applications/{id}` | Delete an application and its interviews | 204 |

### Interview Endpoints

| Method | Endpoint | Description | Success Code |
| --- | --- | --- | --- |
| GET | `/interviews` | Retrieve all interviews | 200 |
| GET | `/interviews/{id}` | Retrieve an interview | 200 |
| GET | `/applications/{id}/interviews` | Retrieve interviews for an application | 200 |
| POST | `/interviews` | Create an interview | 201 |
| PUT | `/interviews/{id}` | Replace interview details | 200 |
| PATCH | `/interviews/{id}/status` | Update interview status | 200 |
| DELETE | `/interviews/{id}` | Delete an interview | 204 |

### Error Responses

| Status Code | Description |
| --- | --- |
| 404 Not Found | Application or interview does not exist |
| 409 Conflict | Invalid application status transition |
| 409 Conflict | Invalid interview status transition |
| 409 Conflict | Application is not eligible for interview creation |
| 409 Conflict | Duplicate interview round |
| 422 Unprocessable Content | Invalid interview schedule |
| 422 Unprocessable Content | Request validation failed |

Successful deletion operations return HTTP 204 No Content.

## Application Management

### Application Data Model

| Field | Type | Requirement |
| --- | --- | --- |
| id | Integer | Server-generated |
| company_name | String | Required, non-blank |
| job_title | String | Required, non-blank |
| job_url | URL | Optional |
| status | Enum | Initially APPLIED |
| applied_date | Date | Required |
| salary_expected | Integer | Optional, non-negative |
| notes | String | Optional |
| created_at | Datetime | Server-generated |
| updated_at | Datetime | Server-generated |

All server-generated timestamps are timezone-aware and use
Indian Standard Time (Asia/Kolkata, UTC+05:30).

### Application Schemas

| Schema | Responsibility |
| --- | --- |
| ApplicationBase | Shared application fields |
| ApplicationCreate | Application creation request |
| ApplicationUpdate | Full application update request |
| ApplicationStatusUpdate | Status-only update request |
| ApplicationResponse | Application response including server-generated fields |

Separate request and response schemas prevent clients from
directly controlling server-generated fields.

### Creating an Application

Send a POST request to `/applications`.

```json
{
    "company_name": "Microsoft",
    "job_title": "Software Engineer",
    "job_url": "https://example.com/jobs/123",
    "applied_date": "2026-12-04",
    "salary_expected": 1500000,
    "notes": "Applied through company website"
}
```

The server generates:

- Application ID.
- Initial application status.
- Creation timestamp.
- Modification timestamp.

Every new application starts with the APPLIED status.

### Application Status Workflow

CareerFlow supports the following application statuses:

- APPLIED
- SHORTLISTED
- INTERVIEW
- OFFERED
- REJECTED
- WITHDRAWN

| Current Status | Allowed Next Statuses |
| --- | --- |
| APPLIED | SHORTLISTED, REJECTED, WITHDRAWN |
| SHORTLISTED | INTERVIEW, REJECTED, WITHDRAWN |
| INTERVIEW | OFFERED, REJECTED, WITHDRAWN |
| OFFERED | WITHDRAWN |
| REJECTED | None |
| WITHDRAWN | None |

Retaining the current status is permitted.

REJECTED and WITHDRAWN are terminal statuses.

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

Invalid status transitions return HTTP 409 Conflict.

Both PUT and PATCH operations enforce the same transition
rules to prevent bypassing business validation.

Invalid status transitions leave the stored application
unchanged.

### Updating Application Status

Send a PATCH request to `/applications/{id}/status`.

```json
{
    "status": "SHORTLISTED"
}
```

An application must be SHORTLISTED or INTERVIEW before new
interviews can be scheduled for it.

## Interview Management

CareerFlow supports multiple interview rounds associated with
a single job application.

### Interview Data Model

| Field | Type | Requirement |
| --- | --- | --- |
| id | Integer | Server-generated |
| application_id | Integer | Required, positive |
| round_number | Integer | Required, positive |
| interview_type | Enum | Required |
| scheduled_at | Datetime | Required, timezone-aware |
| duration_minutes | Integer | Required, positive |
| meeting_url | URL | Optional |
| interviewer_name | String | Optional |
| feedback | String | Optional |
| status | Enum | Initially SCHEDULED |
| created_at | Datetime | Server-generated |
| updated_at | Datetime | Server-generated |

The application_id field is immutable after creation.

An interview cannot be transferred to another application
through the update endpoint.

### Interview Schemas

| Schema | Responsibility |
| --- | --- |
| InterviewBase | Shared interview fields |
| InterviewCreate | Interview creation request |
| InterviewUpdate | Full interview update request |
| InterviewStatusUpdate | Status-only update request |
| InterviewResponse | Interview response including server-generated fields |

InterviewCreate includes application_id but does not expose
the initial interview status.

InterviewUpdate includes status but excludes application_id.

InterviewResponse includes server-generated IDs, status,
application_id, and timestamps.

### Interview Types

The InterviewType enumeration supports:

- HR
- TECHNICAL
- MANAGERIAL
- SYSTEM_DESIGN
- OTHER

### Interview Status Workflow

The InterviewStatus enumeration supports:

- SCHEDULED
- COMPLETED
- CANCELLED

Every newly created interview starts with SCHEDULED status.

| Current Status | Allowed Next Statuses |
| --- | --- |
| SCHEDULED | COMPLETED, CANCELLED |
| COMPLETED | None |
| CANCELLED | None |

Retaining the current status is permitted.

COMPLETED and CANCELLED are terminal statuses.

```mermaid
stateDiagram-v2
    [*] --> SCHEDULED
    SCHEDULED --> COMPLETED
    SCHEDULED --> CANCELLED
    COMPLETED --> [*]
    CANCELLED --> [*]
```

Both PUT and PATCH operations enforce interview status
transition rules.

### Interview Business Rules

#### Application Existence

The associated application must exist before an interview
can be created.

Requests referencing nonexistent applications return
HTTP 404 Not Found.

#### Application Eligibility

New interviews can only be created for applications with
one of the following statuses:

- SHORTLISTED
- INTERVIEW

Applications with APPLIED, OFFERED, REJECTED, or WITHDRAWN
status are not eligible for new interview creation.

Ineligible interview creation requests return
HTTP 409 Conflict.

#### Interview Scheduling

New interviews cannot be scheduled in the past.

Existing interviews cannot be rescheduled to a past datetime.

During updates, schedule validation is performed only when
the scheduled datetime changes.

This allows historical interview records to be updated
without incorrectly rejecting their existing scheduled dates.

For example, feedback can be recorded after an interview
has already taken place.

#### Duplicate Round Validation

Interview round numbers must be unique within an application.

| Application ID | Round Number | Result |
| ---: | ---: | --- |
| 1 | 1 | Allowed |
| 1 | 2 | Allowed |
| 2 | 1 | Allowed |
| 1 | 1 | Rejected as duplicate |

During updates, the current interview is excluded from
duplicate-round validation.

This prevents an interview from being incorrectly identified
as a duplicate of itself.

Duplicate interview rounds return HTTP 409 Conflict.

#### Historical Interview Updates

Application eligibility is enforced during interview
creation but not during updates to existing interviews.

An application may become OFFERED, REJECTED, or WITHDRAWN
after its interviews have taken place.

Users must still be able to record feedback and update
historical interview information.

All other interview update validations remain applicable.

#### Cascading Deletion

Deleting an application removes all interviews associated
with that application.

Interviews associated with unrelated applications are
preserved.

The in-memory implementation coordinates deletion through
ApplicationService.

The PostgreSQL implementation uses a foreign key with
ON DELETE CASCADE.

### Creating an Interview

First, create an application and update its status to
SHORTLISTED or INTERVIEW.

Then send a POST request to `/interviews`.

Replace the scheduled datetime below with a future
timezone-aware datetime before sending the request.

```json
{
    "application_id": 1,
    "round_number": 1,
    "interview_type": "TECHNICAL",
    "scheduled_at": "2027-01-15T11:00:00+05:30",
    "duration_minutes": 60,
    "meeting_url": "https://example.com/interview",
    "interviewer_name": "John Doe",
    "feedback": null
}
```

The server generates:

- Interview ID.
- Initial SCHEDULED status.
- Creation timestamp.
- Modification timestamp.

### Retrieving Interviews for an Application

```http
GET /applications/1/interviews
```

The endpoint returns a list of interviews associated
with application ID 1.

If the application exists but has no interviews, the
endpoint returns an empty list.

If the application does not exist, the endpoint returns
HTTP 404 Not Found.

### Updating Interview Status

Send a PATCH request to `/interviews/{id}/status`.

```json
{
    "status": "COMPLETED"
}
```

## Architecture

CareerFlow follows a layered architecture based on
separation of concerns, dependency injection, and the
Dependency Inversion Principle.

```mermaid
flowchart TD
    Client[HTTP Client]

    Client --> AR[Application Router]
    Client --> IR[Interview Router]

    AR --> AS[ApplicationService]
    IR --> IS[InterviewService]

    AS --> BAR[BaseApplicationRepository]
    AS --> BIR[BaseInterviewRepository]

    IS --> BAR
    IS --> BIR

    AMR[InMemoryApplicationRepository] -. implements .-> BAR
    IMR[InMemoryInterviewRepository] -. implements .-> BIR

    AMR --> ADS[Application Dictionary]
    IMR --> IDS[Interview Dictionary]
```

### Router Layer

Location:

    app/routers/

Responsibilities:

- Handle HTTP requests and responses.
- Receive injected service instances.
- Validate request data through Pydantic schemas.
- Delegate business operations to the service layer.
- Translate domain-specific exceptions into HTTP responses.
- Return appropriate HTTP status codes.
- Serialize response data through response models.

Routers do not instantiate services or directly access
repositories.

Interview endpoints are defined using two APIRouter instances:

- Interview-specific routes under `/interviews`.
- Application-specific interview routes under
  `/applications/{id}/interviews`.

Both routers are registered in the FastAPI application.

### Service Layer

Location:

    app/services/

Responsibilities:

- Implement application and interview business logic.
- Validate application status transitions.
- Validate interview status transitions.
- Enforce application eligibility.
- Validate interview schedules.
- Prevent duplicate interview rounds.
- Coordinate operations across repositories.
- Implement application-level cascading deletion.
- Raise domain-specific exceptions.

Services receive repository dependencies through constructor
injection.

Services depend on abstract repository contracts rather than
concrete storage implementations.

The service layer remains independent of FastAPI's dependency
resolution mechanism and HTTP response handling.

### Repository Abstraction

Location:

    app/repositories/base.py

CareerFlow defines two repository abstractions:

- BaseApplicationRepository
- BaseInterviewRepository

These abstractions use Python's Abstract Base Classes to
define the operations required by the service layer.

#### Application Repository Contract

| Abstract Method | Return Type |
| --- | --- |
| get_all() | list[dict] |
| get_by_id(app_id) | dict |
| create(application) | dict |
| update(app_id, application) | dict |
| update_status(app_id, status) | dict |
| delete(app_id) | None |

#### Interview Repository Contract

| Abstract Method | Return Type |
| --- | --- |
| get_all() | list[dict] |
| get_by_id(interview_id) | dict |
| get_by_application_id(app_id) | list[dict] |
| create(interview_data) | dict |
| update(interview_id, interview_data) | dict |
| update_status(interview_id, status) | dict |
| delete(interview_id) | None |
| delete_by_application_id(app_id) | None |

The abstract classes contain no storage implementation.

Subclasses with unimplemented abstract methods cannot
be instantiated.

Python's ABC mechanism enforces the presence of abstract
method implementations but does not automatically validate
their signatures or behavioral correctness.

### Concrete Repository Layer

Location:

    app/repositories/application_repository.py
    app/repositories/interview_repository.py

The current concrete implementations are:

- InMemoryApplicationRepository
- InMemoryInterviewRepository

Responsibilities:

- Manage in-memory data storage.
- Perform CRUD operations.
- Generate incrementing record IDs.
- Assign initial record statuses.
- Maintain creation and modification timestamps.
- Normalize interview schedules to IST.
- Retrieve interviews by application ID.
- Perform bulk interview deletion.
- Prevent unintended external mutation of stored records.
- Raise exceptions for nonexistent records.

Each repository maintains its own private-by-convention
Python dictionary and incrementing counter.

Dictionary-based record lookup provides average-case
constant-time lookup by ID.

Repository methods return copies of stored dictionaries
to reduce unintended external mutation.

The repository abstraction allows new storage implementations
to be introduced without changing service business logic,
provided they satisfy the same behavioral contracts.

### Schema Layer

Location:

    app/schemas/

Responsibilities:

- Define request and response models.
- Validate incoming application and interview data.
- Define application and interview enumerations.
- Validate URLs and required fields.
- Enforce positive interview round numbers and durations.
- Validate non-negative expected salary values.
- Require timezone-aware interview schedules.
- Serialize outgoing application and interview data.

Separate schemas are used for creation, full updates,
status updates, and responses.

### Exception Handling

Location:

    app/exceptions.py

CareerFlow uses domain-specific exceptions to separate
business failures from HTTP response handling.

| Exception | Meaning |
| --- | --- |
| ApplicationNotFoundError | Application does not exist |
| InterviewNotFoundError | Interview does not exist |
| InvalidStatusTransitionError | Base status transition exception |
| InvalidApplicationStatusTransitionError | Invalid application status transition |
| InvalidInterviewStatusTransitionError | Invalid interview status transition |
| ApplicationNotEligibleForInterviewError | Application cannot accept new interviews |
| DuplicateInterviewRoundError | Interview round already exists |
| InvalidInterviewScheduleError | Interview schedule is invalid |

Repository and service methods raise Python exceptions.

Routers translate those exceptions into HTTP responses.

```mermaid
flowchart LR
    R[Repository] -->|Domain exception| S[Service]
    S -->|Propagated exception| A[Router]
    A -->|HTTPException| F[FastAPI]
    F -->|HTTP response| C[Client]
```

This design allows services to be reused outside the
HTTP framework, including background workers and command-line
applications.

## Dependency Injection

CareerFlow uses constructor dependency injection together
with FastAPI's dependency resolution mechanism.

Both services receive their required repository abstractions
through their constructors.

### ApplicationService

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

ApplicationService depends on:

- BaseApplicationRepository for application operations.
- BaseInterviewRepository for cascading interview deletion.

### InterviewService

```python
class InterviewService:
    def __init__(
        self,
        repository: BaseInterviewRepository,
        application_repository: BaseApplicationRepository,
    ):
        self.repository = repository
        self.application_repository = application_repository
```

InterviewService depends on:

- BaseInterviewRepository for interview operations.
- BaseApplicationRepository for application existence
  and eligibility validation.

### Dependency Providers

Dependency providers are defined in:

    app/dependencies.py

| Provider | Responsibility |
| --- | --- |
| get_app_repository() | Provides the application repository |
| get_int_repository() | Provides the interview repository |
| get_app_service() | Constructs ApplicationService |
| get_int_service() | Constructs InterviewService |

Both services share the same underlying application and
interview repository instances within a server process.

```mermaid
flowchart TD
    AR[Application Router] --> GAS[get_app_service]
    IR[Interview Router] --> GIS[get_int_service]

    GAS --> GAR[get_app_repository]
    GAS --> GIR[get_int_repository]

    GIS --> GAR
    GIS --> GIR

    GAR --> APP[Shared Application Repository]
    GIR --> INT[Shared Interview Repository]
```

The dependency providers select the concrete repository
implementations and supply them to the services.

Neither service constructs its own repository internally.

### Dependency Lifetimes

| Component | Lifetime |
| --- | --- |
| Application repository | Process-wide shared instance |
| Interview repository | Process-wide shared instance |
| Application service | Request-scoped |
| Interview service | Request-scoped |
| Test repositories | One instance per test |
| Direct test service fixtures | One instance per test |

Repository instances persist across HTTP requests within
the same application process.

A service instance is normally constructed for each request.

FastAPI caches resolved dependencies within an individual
request by default.

## Dependency Inversion Principle

The Dependency Inversion Principle is one of the five
SOLID software design principles.

High-level business logic depends on abstractions instead
of directly depending on low-level storage implementations.

In CareerFlow:

- ApplicationService and InterviewService represent
  high-level business logic.
- BaseApplicationRepository and BaseInterviewRepository
  define abstract contracts.
- In-memory repositories provide the current low-level
  storage implementations.

```mermaid
flowchart TD
    AS[ApplicationService] --> BAR[BaseApplicationRepository]
    IS[InterviewService] --> BIR[BaseInterviewRepository]

    AMR[InMemoryApplicationRepository] -. implements .-> BAR
    FAR[FakeApplicationRepository] -. implements .-> BAR
    PAR[PostgreSQLApplicationRepository - Planned] -. implements .-> BAR

    IMR[InMemoryInterviewRepository] -. implements .-> BIR
    PIR[PostgreSQLInterviewRepository - Planned] -. implements .-> BIR
```

Benefits:

- Reduced coupling between business logic and storage.
- Interchangeable repository implementations.
- Easier automated testing.
- Improved maintainability.
- Simpler migration to persistent database storage.

### Dependency Injection vs Dependency Inversion

| Aspect | Dependency Injection | Dependency Inversion |
| --- | --- | --- |
| Category | Implementation technique | SOLID design principle |
| Main concern | How dependencies are supplied | What components depend on |
| Requires abstraction | No | Uses abstractions |
| CareerFlow implementation | Constructor injection | Abstract repository contracts |

CareerFlow combines both approaches.

## Cascading Deletion

Application deletion involves both application and interview
repositories.

### In-Memory Implementation

ApplicationService coordinates the operation:

```python
def delete(self, app_id: int) -> None:
    self.repository.get_by_id(app_id)
    self.interview_repository.delete_by_application_id(app_id)
    self.repository.delete(app_id)
```

The operation follows this sequence:

1. Verify that the parent application exists.
2. Delete interviews associated with the application.
3. Delete the parent application.
4. Return HTTP 204 No Content through the router.

```mermaid
sequenceDiagram
    participant Client
    participant Router
    participant ApplicationService
    participant ApplicationRepository
    participant InterviewRepository

    Client->>Router: DELETE /applications/1
    Router->>ApplicationService: delete(1)
    ApplicationService->>ApplicationRepository: get_by_id(1)
    ApplicationRepository-->>ApplicationService: Application
    ApplicationService->>InterviewRepository: delete_by_application_id(1)
    ApplicationService->>ApplicationRepository: delete(1)
    ApplicationService-->>Router: None
    Router-->>Client: 204 No Content
```

This operation is not currently atomic or concurrency-safe.

### PostgreSQL Implementation

The database enforces cascading deletion using:

```sql
FOREIGN KEY (application_id)
REFERENCES applications(id)
ON DELETE CASCADE
```

PostgreSQL automatically deletes associated interview
records when the parent application is deleted.

The in-memory implementation and PostgreSQL implementation
currently operate independently.

## PostgreSQL Database

CareerFlow includes a relational database schema for
future persistent storage.

### PostgreSQL Setup

Start a local PostgreSQL server and ensure that createdb
and psql are available.

Use a PostgreSQL role with the required database and schema
permissions.

From the repository root, execute the following commands
against a fresh database:

```bash
createdb careerflow

psql -X -v ON_ERROR_STOP=1 -d careerflow \
    -f database/schema.sql

psql -X -v ON_ERROR_STOP=1 -d careerflow \
    -f database/seed.sql

psql -X -v ON_ERROR_STOP=1 -d careerflow \
    -f database/queries.sql

psql -X -v ON_ERROR_STOP=1 -d careerflow \
    -f database/constraint_tests.sql
```

The schema and seed scripts are intended for initial
database setup.

Do not repeatedly execute them against an already initialized
database without accounting for existing types, tables, and
records.

Database migrations will be introduced using Alembic in
a future milestone.

### Database Scripts

| Script | Purpose |
| --- | --- |
| database/schema.sql | Creates ENUM types, tables, and relational constraints |
| database/seed.sql | Inserts sample database records |
| database/queries.sql | Demonstrates relational queries and aggregations |
| database/constraint_tests.sql | Validates database constraints and produces test results |

### Database ENUM Types

The database defines three ENUM types.

#### application_status

```sql
CREATE TYPE application_status AS ENUM (
    'APPLIED',
    'SHORTLISTED',
    'INTERVIEW',
    'OFFERED',
    'REJECTED',
    'WITHDRAWN'
);
```

#### interview_type

```sql
CREATE TYPE interview_type AS ENUM (
    'HR',
    'TECHNICAL',
    'MANAGERIAL',
    'SYSTEM_DESIGN',
    'OTHER'
);
```

#### interview_status

```sql
CREATE TYPE interview_status AS ENUM (
    'SCHEDULED',
    'COMPLETED',
    'CANCELLED'
);
```

### Database Schema

| Table | Purpose | Seed Rows |
| --- | --- | ---: |
| users | User records with unique email addresses | 3 |
| companies | Company records | 5 |
| applications | Job applications linked to users and companies | 20 |
| application_status_history | Application status change history | 45 |
| interviews | Interview rounds linked to applications | 5 |
| Total | | 78 |

### Entity Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ APPLICATIONS : owns
    COMPANIES ||--o{ APPLICATIONS : receives
    APPLICATIONS ||--o{ APPLICATION_STATUS_HISTORY : tracks
    APPLICATIONS ||--o{ INTERVIEWS : contains

    USERS {
        int id PK
        string email UK
        string password_hash
        string full_name
        timestamptz created_at
        timestamptz updated_at
    }

    COMPANIES {
        int id PK
        string name
        string website
        timestamptz created_at
        timestamptz updated_at
    }

    APPLICATIONS {
        int id PK
        int user_id FK
        int company_id FK
        string job_title
        string job_url
        enum status
        date applied_date
        int salary_expected
        string notes
        timestamptz created_at
        timestamptz updated_at
    }

    APPLICATION_STATUS_HISTORY {
        int id PK
        int application_id FK
        enum old_status
        enum new_status
        timestamptz changed_at
    }

    INTERVIEWS {
        int id PK
        int application_id FK
        int round_number
        enum interview_type
        timestamptz scheduled_at
        int duration_minutes
        string meeting_url
        string interviewer_name
        string feedback
        enum status
        timestamptz created_at
        timestamptz updated_at
    }
```

### Interviews Table

```sql
CREATE TABLE interviews (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    application_id INTEGER NOT NULL,

    round_number INTEGER NOT NULL,

    interview_type interview_type NOT NULL,

    scheduled_at TIMESTAMPTZ NOT NULL,

    duration_minutes INTEGER NOT NULL,

    meeting_url TEXT,

    interviewer_name TEXT,

    feedback TEXT,

    status interview_status NOT NULL DEFAULT 'SCHEDULED',

    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_interviews_application
        FOREIGN KEY (application_id)
        REFERENCES applications(id)
        ON DELETE CASCADE,

    CONSTRAINT uq_interviews_application_round
        UNIQUE (application_id, round_number),

    CONSTRAINT chk_interviews_round_number
        CHECK (round_number > 0),

    CONSTRAINT chk_interviews_duration
        CHECK (duration_minutes > 0)
);
```

### Relational Integrity

The database enforces:

- Primary key uniqueness.
- Server-generated identity columns.
- Unique user email addresses.
- Foreign key referential integrity.
- Required column constraints.
- ENUM-based status validation.
- ENUM-based interview type validation.
- Non-negative expected salary values.
- Positive interview duration.
- Positive interview round numbers.
- Composite uniqueness of application_id and round_number.

Application foreign keys referencing users and companies
use ON DELETE RESTRICT.

This prevents users or companies from being deleted while
dependent applications exist.

Application status history and interview foreign keys
use ON DELETE CASCADE.

Deleting an application automatically removes its associated
status history and interview records.

### Composite Unique Constraint

The interview table uses:

```sql
UNIQUE (application_id, round_number)
```

This ensures that an interview round cannot occur more
than once within the same application.

Different applications can have identical round numbers.

The database unique constraint protects this invariant
even when concurrent transactions attempt duplicate inserts.

Application-level validation remains useful for providing
meaningful business error messages.

### Database Seed Data

The seed script inserts:

- 3 users.
- 5 companies.
- 20 job applications.
- 45 application status history records.
- 5 interview records.

The interview seed records include multiple interview types,
statuses, durations, and schedules.

| Interview Status | Seed Records |
| --- | ---: |
| SCHEDULED | 2 |
| COMPLETED | 2 |
| CANCELLED | 1 |
| Total | 5 |

Interview seed records are associated with applications
using relational joins.

This avoids depending on hardcoded application identity values.

The seed script uses a common table expression and joins
on user email, company name, and job title to identify
the intended applications in the sample dataset.

### Timestamp Management

The database uses TIMESTAMPTZ for timezone-aware timestamps.

The schema and seed scripts configure their PostgreSQL
sessions to Indian Standard Time:

```sql
SET TIME ZONE 'Asia/Kolkata';
```

To display timestamps in IST in another PostgreSQL session,
execute the same command in that session.

TIMESTAMPTZ represents an absolute point in time.
PostgreSQL displays that timestamp according to the current
session timezone.

Creation and modification timestamps default to
CURRENT_TIMESTAMP during insertion.

The database does not currently update updated_at
automatically when a row is modified.

Application-side repository implementations currently manage
modification timestamps for in-memory records.

### Database Constraints vs Business Rules

Not every business rule is enforced directly by the database.

| Validation | Service Layer | Database |
| --- | --- | --- |
| Application existence | Yes | Foreign key |
| Unique interview round | Yes | Composite UNIQUE |
| Positive interview duration | Pydantic schema | CHECK |
| Positive round number | Pydantic schema | CHECK |
| Interview scheduling eligibility | Yes | No |
| Schedule must not be in the past | Yes | No |
| Valid status transitions | Yes | No |
| Cascading deletion | Coordinated deletion | ON DELETE CASCADE |

ENUM types restrict stored status values but do not enforce
status transition workflows.

A database CHECK constraint requiring scheduled_at to always
be in the future is intentionally avoided because historical
interviews remain valid records after their scheduled time
has passed.

### SQL Query Exercises

The queries.sql file demonstrates relational database
operations using the CareerFlow dataset.

Topics include:

- INNER JOIN.
- LEFT JOIN.
- GROUP BY.
- HAVING.
- Aggregate functions.
- Conditional aggregation.
- NULL handling.
- NOT EXISTS.
- Date-based filtering.
- Sorting and limiting results.
- Application status history retrieval.
- Offer-rate calculation.

### Example Interview Query

Retrieve interviews together with application, user,
and company information:

```sql
SELECT
    i.id AS interview_id,
    u.full_name,
    c.name AS company_name,
    a.job_title,
    i.round_number,
    i.interview_type,
    i.scheduled_at,
    i.duration_minutes,
    i.status
FROM interviews i
INNER JOIN applications a
    ON a.id = i.application_id
INNER JOIN users u
    ON u.id = a.user_id
INNER JOIN companies c
    ON c.id = a.company_id
ORDER BY
    u.full_name,
    c.name,
    i.round_number;
```

### Current Persistence Status

The PostgreSQL database is not yet connected to the REST API.

The API currently uses:

- InMemoryApplicationRepository.
- InMemoryInterviewRepository.

API-created records remain in memory.

SQL seed records remain in PostgreSQL.

The two storage systems operate independently.

SQLAlchemy integration will introduce persistent
PostgreSQL-backed repository implementations.

## Python OOP and Structural Typing

A standalone exercise demonstrating Python Protocols
is available at:

    exercises/day05_protocol.py

The exercise defines a NotificationSender protocol and
two compatible implementations:

- EmailSender
- SMSSender

Neither implementation explicitly inherits from the
NotificationSender protocol.

The exercise demonstrates structural typing, where a
class satisfies a protocol by providing compatible
methods and attributes.

### ABC vs Protocol

| Aspect | ABC | Protocol |
| --- | --- | --- |
| Typing approach | Primarily nominal | Structural |
| Explicit inheritance | Normally required | Not required |
| Abstract method enforcement | Runtime | Primarily static type checking |
| CareerFlow usage | Repository abstraction | Standalone learning exercise |

Run the exercise:

```bash
uv run python exercises/day05_protocol.py
```

Expected output:

    Email sent!
    SMS sent!

## Automated Testing

CareerFlow includes automated tests covering repository
operations, business logic, API integration, dependency
injection, and repository abstraction.

The test suite uses pytest, FastAPI TestClient, and
pytest-cov.

### Application Repository Tests

Coverage includes:

- Application creation.
- Application retrieval.
- Application updates.
- Application deletion.
- Server-generated IDs.
- Initial application status.
- Missing application handling.
- Independent repository instances.
- Protection against unintended data mutation.

### Application Service Tests

Coverage includes:

- Application business rules.
- Valid and invalid status transitions.
- PUT and PATCH transition enforcement.
- Missing application handling.
- Preservation of records following invalid operations.

### Application API Integration Tests

Coverage includes:

- HTTP endpoints and status codes.
- Request validation.
- Response serialization.
- Unique ID generation.
- Server-generated fields.
- Timestamp management.

### Interview Repository Tests

Coverage includes:

- Interview creation.
- Server-generated fields.
- IST timestamp management.
- Retrieval by interview ID.
- Retrieval of all interviews.
- Retrieval by application ID.
- Interview updates.
- Interview status updates.
- Individual interview deletion.
- Bulk deletion by application ID.
- Missing interview handling.
- Protection against unintended external mutation.

### Interview Service Tests

Coverage includes:

- Interview creation for eligible applications.
- Rejection of ineligible applications.
- Missing application handling.
- Rejection of historical schedules during creation.
- Duplicate interview round validation.
- Identical round numbers across different applications.
- Valid interview status transitions.
- Invalid terminal status transitions.
- Updating an interview without changing its round number.
- Rejection of duplicate rounds during updates.
- Updating feedback for historical interviews.
- Cascading interview deletion.

The service tests use real in-memory repositories.

They exercise business logic together with repository
behavior and can therefore be classified as component-level
integration tests rather than strictly isolated unit tests.

### Interview API Integration Tests

Coverage includes:

- Empty interview collection responses.
- Successful interview creation.
- Interview retrieval.
- Missing interview responses.
- Application-specific interview retrieval.
- Ineligible application errors.
- Duplicate interview round errors.
- Invalid schedule errors.
- Request validation errors.
- Full interview updates.
- Interview status updates.
- Invalid status transitions.
- Successful interview deletion.
- Cascading deletion through the application endpoint.
- Preservation of unrelated application and interview records.

### Dependency Injection Tests

Coverage includes:

- Correct constructor injection.
- Shared repository state.
- Independent repository instances.
- Repository state persistence across HTTP requests.
- FastAPI dependency substitution.

### Repository Abstraction Tests

Coverage includes:

- Prevention of abstract class instantiation.
- Prevention of incomplete subclass instantiation.
- Concrete repository inheritance.
- Service compatibility with a fake repository.
- API integration using a fake repository override.

## Test Isolation

Pytest fixtures create fresh application and interview
repository instances for each test.

Both services share the same isolated repository instances
within an individual test.

API integration tests override both FastAPI repository
dependencies:

```python
app.dependency_overrides[get_app_repository] = (
    lambda: app_repository
)

app.dependency_overrides[get_int_repository] = (
    lambda: int_repository
)
```

The overrides are removed during fixture teardown:

```python
finally:
    app.dependency_overrides.pop(get_app_repository, None)
    app.dependency_overrides.pop(get_int_repository, None)
```

This approach ensures that:

- Tests do not modify the application's shared repositories.
- Tests do not depend on previous test records.
- Application and interview records remain consistent
  within individual tests.
- Application cascading deletion can be tested across
  both repository instances.
- Dependency overrides do not leak between tests.

A dedicated dependency lifetime test exercises the original
dependency chain without overrides.

### Test Fixtures

Fixtures provide reusable test dependencies and data,
including:

- Application repository.
- Interview repository.
- Application service.
- Interview service.
- Sample application data.
- Sample interview data.
- Eligible applications.
- FastAPI TestClient.

Pytest's default function-scoped fixtures provide a fresh
instance for each test function.

Multiple operations within the same test share that test's
fixture instance.

### Dynamic Test Data

Interview schedules are generated dynamically using IST:

```python
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")

scheduled_at = datetime.now(IST) + timedelta(days=1)
```

This prevents tests from failing simply because a hardcoded
future date has become a past date.

### Arrange-Act-Assert Pattern

Tests follow the Arrange-Act-Assert pattern:

1. Arrange the required repositories, services, and records.
2. Act by executing the operation under test.
3. Assert that the result and resulting state are correct.

Historical interview tests prepare records directly through
the repository to simulate interviews whose scheduled time
has already passed.

The service layer is then used to verify that feedback and
status updates remain valid.

### Parametrized Testing

Pytest parametrization allows multiple input scenarios to
be tested using a single test function.

```python
@pytest.mark.parametrize(
    "field,invalid_value",
    [
        ("round_number", 0),
        ("duration_minutes", -1),
        ("interview_type", "INVALID"),
    ],
)
def test_invalid_interview_fields(
    client,
    valid_interview_data,
    field,
    invalid_value,
):
    response = client.post(
        "/interviews",
        json={
            **valid_interview_data,
            field: invalid_value,
        },
    )

    assert response.status_code == 422
```

The actual interview API suite includes additional invalid
field combinations.

### Fake Repository

FakeApplicationRepository implements the application
repository abstraction for targeted tests.

It intentionally uses a simplified single-record storage
implementation.

It verifies that ApplicationService and the REST API can
operate with an alternative repository implementation.

It is not intended to replace the application's regular
repository.

## Running Tests

### Complete Python Test Suite

```bash
uv run pytest -v
```

### Statement Coverage

```bash
uv run pytest --cov=app --cov-report=term-missing
```

### Minimum Coverage Requirement

Enforce the current minimum statement coverage of 95%:

```bash
uv run pytest --cov=app --cov-report=term-missing \
    --cov-fail-under=95
```

### Application Tests

```bash
uv run pytest tests/test_application_repository.py -v
uv run pytest tests/test_application_service.py -v
uv run pytest tests/test_applications.py -v
```

### Interview Tests

```bash
uv run pytest tests/test_interview_repository.py -v
uv run pytest tests/test_interview_service.py -v
uv run pytest tests/test_interviews.py -v
```

### Architecture Tests

```bash
uv run pytest tests/test_dependencies.py -v
uv run pytest tests/test_repository_abstraction.py -v
```

### HTML Coverage Report

```bash
uv run pytest --cov=app --cov-report=html
```

The generated report is available at:

    htmlcov/index.html

### PostgreSQL Constraint Tests

Ensure the database schema and seed data have been
initialized before running the constraint tests.

```bash
psql -X -v ON_ERROR_STOP=1 -d careerflow \
    -f database/constraint_tests.sql
```

The script prints individual test results and an overall
pass/fail summary.

## Test Results

### Python Automated Tests

Latest recorded local test run:

| Test Category | Tests Passed |
| --- | ---: |
| Application repository | 10 |
| Application service | 79 |
| Application API integration | 34 |
| Dependency injection | 5 |
| Repository abstraction | 5 |
| Interview repository | 11 |
| Interview service | 15 |
| Interview API integration | 24 |
| Total | 183 |

Summary:

- Collected tests: 183.
- Passed tests: 183.
- Failed tests: 0.
- Pass percentage: 100%.
- Execution time: 0.56 seconds.

Day 7 introduced 42 new test functions covering interview
management and cross-entity behavior.

Parametrized tests increased the number of newly collected
test cases to 50.

### Statement Coverage

| Module | Statements | Missed | Coverage |
| --- | ---: | ---: | ---: |
| app/__init__.py | 0 | 0 | 100% |
| app/dependencies.py | 17 | 0 | 100% |
| app/exceptions.py | 8 | 0 | 100% |
| app/main.py | 10 | 0 | 100% |
| app/repositories/application_repository.py | 46 | 0 | 100% |
| app/repositories/base.py | 5 | 0 | 100% |
| app/repositories/interview_repository.py | 57 | 0 | 100% |
| app/routers/applications.py | 42 | 0 | 100% |
| app/routers/interviews.py | 66 | 13 | 80% |
| app/schemas/application.py | 24 | 0 | 100% |
| app/schemas/interview.py | 24 | 0 | 100% |
| app/services/application_service.py | 31 | 0 | 100% |
| app/services/interview_service.py | 59 | 3 | 95% |
| Total | 389 | 16 | 96% |

The latest recorded run covered 373 out of 389 executable
statements.

The overall statement coverage exceeds the current
minimum requirement of 95%.

Uncovered statements remain primarily in interview
router exception handling and interview service
validation paths.

Coverage applies to the app package and does not include
standalone exercises.

Statement coverage does not represent exhaustive branch
coverage or guarantee the absence of defects.

### PostgreSQL Constraint Tests

The database constraint testing script contains 16 tests.

The original 11 tests verify the application-related
relational constraints introduced during Day 6.

Five additional tests verify interview-related constraints.

| Test ID | Constraint Test | Expected SQLSTATE | Result |
| ---: | --- | --- | --- |
| 12 | Invalid interview application foreign key | 23503 | PASS |
| 13 | Duplicate interview round | 23505 | PASS |
| 14 | Invalid interview round number | 23514 | PASS |
| 15 | Invalid interview duration | 23514 | PASS |
| 16 | Interview cascading deletion | 00000 | PASS |

Latest recorded database test results:

| Metric | Result |
| --- | ---: |
| Total tests | 16 |
| Passed | 16 |
| Failed | 0 |
| Pass percentage | 100% |

### Database Testing Implementation

Database tests use PL/pgSQL anonymous DO blocks.

Constraint violations are evaluated using:

- Dynamic SQL execution.
- Exception handling.
- SQLSTATE codes.
- Named constraint verification.
- GET STACKED DIAGNOSTICS.
- Temporary test result tables.

| SQLSTATE | Meaning |
| --- | --- |
| 23505 | Unique constraint violation |
| 23503 | Foreign key violation |
| 23514 | CHECK constraint violation |
| 23502 | NOT NULL violation |
| 22P02 | Invalid text representation |
| 00000 | Successful completion |

The tests verify both expected SQLSTATE codes and
constraint names for named constraint violations.

This helps ensure that a test fails for the intended
reason rather than an unrelated database error.

The cascading deletion test verifies that:

1. The selected parent application is deleted.
2. Its associated interviews are deleted.
3. Unrelated interviews are preserved.

Database tests execute within an outer transaction.

A final ROLLBACK restores modified and deleted data.

Identity sequence increments are not rolled back.

The test script reports logical test failures through
its results table and summary.

A reported FAIL result must be checked explicitly; it
does not necessarily cause a nonzero psql exit code.

## Development Milestones

| Day | Milestone | Python Tests | Database Tests |
| --- | --- | ---: | ---: |
| 3 | Layered architecture and application business logic | 123 | - |
| 4 | Dependency injection and dependency lifetimes | 128 | - |
| 5 | Repository abstraction and dependency inversion | 133 | - |
| 6 | PostgreSQL schema, seed data, and constraint tests | 133 | 11 |
| 7 | Interview management and cross-entity business rules | 183 | 16 |

### Day 7 Accomplishments

- Added Interview Management functionality.
- Defined interview request and response schemas.
- Introduced an interview repository abstraction.
- Implemented an in-memory interview repository.
- Implemented interview business rules.
- Added seven interview API endpoints.
- Extended dependency injection to support both repositories.
- Implemented cascading application deletion.
- Extended the PostgreSQL relational schema.
- Added five interview seed records.
- Added five database constraint tests.
- Added 50 collected Python test cases.
- Preserved all 133 existing passing Python tests.
- Achieved 183 passing Python tests.
- Achieved 96% statement coverage.
- Achieved 16 passing PostgreSQL constraint tests.

## Current Limitations

- API data is stored in memory and is lost when the
  application process restarts.

- Repository state is not shared between multiple
  worker processes.

- PostgreSQL is not yet connected to the REST API.

- In-memory repository operations are not concurrency-safe.

- Duplicate-round service validation is not atomic under
  concurrent requests.

- Application and interview deletion is not atomic at
  the in-memory service layer.

- Authentication and authorization are not implemented.

- User-level data isolation is not implemented in the API.

- Application status history is represented in the
  PostgreSQL schema but is not yet maintained by the API.

- Pagination, filtering, sorting, and search are not
  implemented.

- Repository contracts currently use Pydantic schemas
  and dictionaries.

- Database modification timestamps are not automatically
  updated.

- Database schema changes are not yet managed through
  a migration framework.

- Interview reminders and background tasks are not implemented.

- Statement coverage is not exhaustive.

## Planned Improvements

### Database and Persistence

- SQLAlchemy ORM integration.
- PostgreSQL-backed application repository.
- PostgreSQL-backed interview repository.
- Database session management.
- Alembic database migrations.
- ORM relationships.
- Persistent application status history.
- Database transactions and atomic operations.
- Indexing and query optimization.

### Backend Engineering

- Pagination, filtering, sorting, and search.
- JWT-based authentication.
- Secure password hashing.
- User-level authorization.
- Data isolation between users.
- API security improvements.
- Asynchronous operations.
- Redis caching.
- Background tasks.
- Interview reminders.
- Concurrency control.
- Idempotent operations.

### Frontend Engineering

- React frontend.
- TypeScript integration.
- Application management dashboard.
- Interview scheduling interface.
- Application status tracking.
- Interview history and feedback interface.
- Filtering and searching.

### DevOps and Production Engineering

- Docker containerization.
- CI/CD using GitHub Actions.
- Environment-based configuration.
- Structured logging.
- Application observability.
- Performance testing.
- Production deployment.

## Learning Objectives

CareerFlow is intended to demonstrate practical backend
software engineering concepts through incremental development.

Concepts implemented so far include:

- REST API design.
- HTTP request and response handling.
- Pydantic schema validation.
- Server-generated fields.
- Layered architecture.
- Separation of concerns.
- Dependency injection.
- Dependency inversion.
- Abstract Base Classes.
- Structural typing.
- Repository patterns.
- Domain-specific exceptions.
- Business rule validation.
- Status transition workflows.
- Cross-entity business operations.
- Cascading deletion.
- Relational database modeling.
- Primary and foreign keys.
- Composite unique constraints.
- SQL joins and aggregations.
- Database constraint testing.
- Automated Python testing.
- API integration testing.
- Dependency overrides.
- Test isolation.
- Parametrized testing.
- Statement coverage measurement.
- Timezone-aware datetime management.

## Author

Mihir Gupta

B.Tech, Electrical Engineering
Indian Institute of Technology Kanpur

GitHub: https://github.com/mihirg42
