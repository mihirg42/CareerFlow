# CareerFlow

CareerFlow is a job application management platform built using
FastAPI and Python. It enables users to manage job applications,
track their progress, and enforce application status workflows.

The project is being developed incrementally as part of a
90-day Software Engineering, AI Engineering, and Machine
Learning Engineering curriculum.

## Features

- Create, retrieve, update, and delete job applications
- Track application statuses
- Enforce valid status transitions
- Request validation using Pydantic
- Server-generated unique application IDs
- Timezone-aware creation and modification timestamps
- Layered architecture with separation of concerns
- Constructor-based dependency injection
- FastAPI dependency providers and nested dependencies
- Configurable dependency lifetimes
- Repository abstraction using Abstract Base Classes
- Dependency Inversion Principle
- Interchangeable repository implementations
- Isolated automated testing

## Technology Stack

| Technology | Purpose                               |
| ---------- | ------------------------------------- |
| Python     | Backend programming language          |
| FastAPI    | REST API framework                    |
| Pydantic   | Data validation and serialization     |
| Uvicorn    | ASGI server                           |
| ABC        | Repository abstraction                |
| pytest     | Automated testing                     |
| pytest-cov | Code coverage measurement             |
| HTTPX      | HTTP integration testing              |
| uv         | Dependency and environment management |
| PostgreSQL | Relational schema and standalone SQL scripts |

## Project Structure

    careerflow/
    ├── app/
    │   ├── __init__.py
    │   ├── main.py
    │   ├── dependencies.py
    │   ├── exceptions.py
    │   ├── routers/
    │   │   └── applications.py
    │   ├── schemas/
    │   │   └── application.py
    │   ├── services/
    │   │   └── application_service.py
    │   └── repositories/
    │       ├── base.py
    │       └── application_repository.py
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

- Python compatible with the project's pyproject.toml
- uv package manager
- Git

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

```bash
uv run uvicorn app.main:app --reload
```

The application will be available at:

- API: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## PostgreSQL Setup (Day 6)

Start a local PostgreSQL server and make sure `createdb` and `psql`
are available. From the repository root, use a PostgreSQL role that
can create databases and run the scripts against a fresh database.

```bash
createdb careerflow
psql -X -v ON_ERROR_STOP=1 -d careerflow -f database/schema.sql
psql -X -v ON_ERROR_STOP=1 -d careerflow -f database/seed.sql
psql -X -v ON_ERROR_STOP=1 -d careerflow -f database/queries.sql
psql -X -v ON_ERROR_STOP=1 -d careerflow -f database/constraint_tests.sql
```

| Script | Purpose |
| --- | --- |
| `database/schema.sql` | Creates the application status enum, four tables, and their constraints. |
| `database/seed.sql` | Loads sample users, companies, applications, and status history. |
| `database/queries.sql` | Demonstrates joins and grouped counts for applications, users, and companies. |
| `database/constraint_tests.sql` | Prints detailed results and a pass/fail summary, then rolls back the test data changes. |

### Database Schema

| Table | Purpose and relationships | Seed rows |
| --- | --- | ---: |
| `users` | User records with a unique email address. | 3 |
| `companies` | Company records with a name and optional website. | 5 |
| `applications` | Job applications, each linked to one user and one company. The status defaults to `APPLIED`. | 20 |
| `application_status_history` | Status history for an application, with an optional previous status, a required new status, and a change timestamp. | 45 |

The application foreign keys use `ON DELETE RESTRICT`, so a user or
company with linked applications cannot be deleted. The history foreign
key uses `ON DELETE CASCADE`, so deleting an application also deletes
its status history.

The schema uses `TIMESTAMPTZ` for audit timestamps. The schema and seed
scripts set their PostgreSQL sessions to Indian Standard Time
(`Asia/Kolkata`, UTC+05:30). To display timestamps in IST in a separate
`psql` session, run `SET TIME ZONE 'Asia/Kolkata';` in that session.

The FastAPI application still uses `InMemoryApplicationRepository`.
The SQL scripts run independently of the API. Seeded rows are available
in PostgreSQL, and API changes stay in memory until the process restarts.

## API Endpoints

| Method | Endpoint                  | Description                 | Success Code |
| ------ | ------------------------- | --------------------------- | ------------ |
| GET    | /health                   | Application health check    | 200          |
| GET    | /applications             | Retrieve all applications   | 200          |
| GET    | /applications/{id}        | Retrieve an application     | 200          |
| POST   | /applications             | Create an application       | 201          |
| PUT    | /applications/{id}        | Replace application details | 200          |
| PATCH  | /applications/{id}/status | Update application status   | 200          |
| DELETE | /applications/{id}        | Delete an application       | 204          |

### Error Responses

| Status Code | Description                           |
| ----------- | ------------------------------------- |
| 404         | Application not found                 |
| 409         | Invalid application status transition |
| 422         | Request validation failed             |

## Application Data Model

| Field           | Type     | Requirement            |
| --------------- | -------- | ---------------------- |
| id              | Integer  | Server-generated       |
| company_name    | String   | Required, non-blank    |
| job_title       | String   | Required, non-blank    |
| job_url         | URL      | Optional               |
| status          | Enum     | Initially APPLIED      |
| applied_date    | Date     | Required               |
| salary_expected | Integer  | Optional, non-negative |
| notes           | String   | Optional               |
| created_at      | Datetime | Server-generated       |
| updated_at      | Datetime | Server-generated       |

All server-generated timestamps are timezone-aware and use
Indian Standard Time (Asia/Kolkata, UTC+05:30).

## Example API Request

Create a new application using POST /applications:

```json
{
  "company_name": "Microsoft",
  "job_title": "Software Engineer",
  "job_url": "https://example.com/jobs/123",
  "applied_date": "2026-11-29",
  "salary_expected": 1500000,
  "notes": "Applied through company website"
}
```

The server generates the application ID, initial status,
creation timestamp, and modification timestamp.

## Application Status Workflow

Every new application starts with the APPLIED status.

| Current Status | Allowed Next Statuses            |
| -------------- | -------------------------------- |
| APPLIED        | SHORTLISTED, REJECTED, WITHDRAWN |
| SHORTLISTED    | INTERVIEW, REJECTED, WITHDRAWN   |
| INTERVIEW      | OFFERED, REJECTED, WITHDRAWN     |
| OFFERED        | WITHDRAWN                        |
| REJECTED       | None                             |
| WITHDRAWN      | None                             |

Retaining the current status is permitted.

Invalid status transitions return HTTP 409 Conflict.

Both PUT and PATCH operations enforce the same transition
rules to prevent bypassing business validation.

Invalid status transitions leave the stored application
unchanged.

## Architecture

CareerFlow follows a layered architecture based on
separation of concerns, dependency injection, and the
Dependency Inversion Principle.

    HTTP Client
         |
         v
       Router
         |
         v
    ApplicationService
         |
         v
    BaseApplicationRepository
         ^
         |
    InMemoryApplicationRepository
         |
         v
    In-Memory Storage

### Router Layer

Responsibilities:

- Handling HTTP requests and responses
- Receiving injected service instances
- Request validation through Pydantic schemas
- Translating application exceptions into HTTP responses
- Returning appropriate HTTP status codes

The router does not instantiate the service or directly
access the repository.

### Service Layer

Responsibilities:

- Implementing business logic
- Validating application status transitions
- Coordinating repository operations
- Raising business-level exceptions

The service receives its repository through constructor
dependency injection.

It depends on the abstract repository contract rather
than a concrete storage implementation.

The service remains independent of FastAPI's dependency
resolution mechanism.

### Repository Abstraction

The repository contract is defined in:

    app/repositories/base.py

BaseApplicationRepository is an Abstract Base Class
that declares the operations required by the service.

| Abstract Method               | Return Type |
| ----------------------------- | ----------- |
| get_all()                     | list[dict]  |
| get_by_id(app_id)             | dict        |
| create(application)           | dict        |
| update(app_id, application)   | dict        |
| update_status(app_id, status) | dict        |
| delete(app_id)                | None        |

The abstract class contains no storage implementation.

Subclasses with unimplemented abstract methods cannot
be instantiated.

### Concrete Repository Layer

InMemoryApplicationRepository implements
BaseApplicationRepository.

Responsibilities:

- Managing in-memory application storage
- Performing CRUD operations
- Generating incrementing application IDs
- Assigning the initial application status
- Managing creation and modification timestamps
- Preventing unintended mutation of stored records
- Handling missing application records

The repository uses a private-by-convention Python
dictionary and an incrementing counter.

The repository abstraction allows additional storage
implementations to be introduced without changing the
service's business logic, provided they satisfy the
same behavioral contract.

### Schema Layer

Responsibilities:

- Defining request and response models
- Validating incoming application data
- Defining application status enumerations
- Serializing outgoing application data

Separate schemas are used for creation, full updates,
status updates, and responses.

## Dependency Injection

CareerFlow uses constructor dependency injection together
with FastAPI's dependency resolution mechanism.

```python
class ApplicationService:
    def __init__(self, repository: BaseApplicationRepository):
        self.repository = repository
```

The service receives its dependency externally rather
than constructing it internally.

Dependency providers are defined in:

    app/dependencies.py

The dependency resolution chain is:

    InMemoryApplicationRepository
               |
               v
        get_repository()
               |
               v
        get_service(repository)
               |
               v
          API Endpoint

The dependency provider selects the concrete repository
implementation and supplies it to the service.

## Dependency Inversion Principle

The Dependency Inversion Principle is one of the five
SOLID software design principles.

It states that high-level modules should not depend on
low-level modules. Both should depend on abstractions.

In CareerFlow:

- ApplicationService represents high-level business logic.
- BaseApplicationRepository defines the abstraction.
- InMemoryApplicationRepository provides the low-level
  storage implementation.

  ApplicationService
  |
  | depends on
  v
  BaseApplicationRepository
  ^
  | implements
  |
  InMemoryApplicationRepository

Future repository implementations can follow the same
contract.

    BaseApplicationRepository
        ├── InMemoryApplicationRepository
        ├── FakeApplicationRepository (testing)
        └── PostgreSQLApplicationRepository (planned)

Benefits:

- Reduced coupling between business logic and storage
- Interchangeable repository implementations
- Easier unit testing
- Improved maintainability
- Simpler migration to database-backed storage

### Dependency Injection vs Dependency Inversion

| Aspect                    | Dependency Injection          | Dependency Inversion         |
| ------------------------- | ----------------------------- | ---------------------------- |
| Category                  | Implementation technique      | SOLID design principle       |
| Main concern              | How dependencies are supplied | What components depend on    |
| Requires abstraction      | No                            | Yes                          |
| CareerFlow implementation | Constructor injection         | Abstract repository contract |

CareerFlow combines both approaches.

## Dependency Lifetimes

| Component                   | Lifetime                     |
| --------------------------- | ---------------------------- |
| Application repository      | Process-wide shared instance |
| Application service         | Request-scoped               |
| Test repository             | One instance per test        |
| Direct test service fixture | One instance per test        |

The repository is shared across HTTP requests within
the same application process.

A new service instance is normally created for each
request using the shared repository.

FastAPI caches resolved dependencies within an individual
request by default.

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

| Aspect                      | ABC                    | Protocol                       |
| --------------------------- | ---------------------- | ------------------------------ |
| Typing approach             | Primarily nominal      | Structural                     |
| Explicit inheritance        | Normally required      | Not required                   |
| Abstract method enforcement | Runtime                | Primarily static type checking |
| CareerFlow usage            | Repository abstraction | Standalone learning exercise   |

Python ABCs enforce abstract method implementation
before instantiation, but do not automatically verify
method signatures or implementation correctness.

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

### Repository Tests

- CRUD operations
- Independent repository instances
- Missing application handling
- Protection against unintended data mutation

### Service Tests

- Business rule validation
- Valid and invalid status transitions
- PUT and PATCH transition enforcement
- Missing application handling
- Preservation of data after invalid operations

### API Integration Tests

- HTTP endpoints and response codes
- Request validation
- Response serialization
- Unique ID generation
- Server-generated fields
- Timestamp management

### Dependency Injection Tests

- Correct constructor injection
- Shared repository state across services
- Isolated repository instances
- Data persistence across HTTP requests
- FastAPI dependency substitution

### Repository Abstraction Tests

- Prevention of abstract class instantiation
- Prevention of incomplete subclass instantiation
- Concrete repository inheritance verification
- Service compatibility with a fake repository
- API integration using a fake repository override

## Test Isolation

Pytest fixtures provide fresh repository instances for
individual tests.

API integration tests use FastAPI's dependency_overrides
mechanism to substitute the application's shared
repository with an isolated test repository.

```python
app.dependency_overrides[get_repository] = lambda: repository
```

Dependency overrides are removed after each test to
prevent state leakage.

A dedicated dependency lifetime test exercises the
original dependency chain without overrides.

### Fake Repository

FakeApplicationRepository implements the abstract
repository contract for targeted testing.

It intentionally uses a simplified single-record
storage implementation.

It verifies that the service and API can work with
an alternative repository implementation.

It is not intended to replace the production repository.

## Running Tests

Run the complete test suite:

```bash
uv run pytest -v
```

Run tests with statement coverage:

```bash
uv run pytest --cov=app --cov-report=term-missing
```

Enforce a minimum coverage requirement of 90%:

```bash
uv run pytest --cov=app --cov-report=term-missing --cov-fail-under=90
```

Run repository abstraction tests independently:

```bash
uv run pytest tests/test_repository_abstraction.py -v
```

Generate an HTML coverage report:

```bash
uv run pytest --cov=app --cov-report=html
```

The generated report is available at:

    htmlcov/index.html

## Test Results

Latest recorded local test run:

| Test Category          | Tests Passed |
| ---------------------- | -----------: |
| Repository             |           10 |
| Service                |           79 |
| API integration        |           34 |
| Dependency injection   |            5 |
| Repository abstraction |            5 |
| Total                  |          133 |

### Statement Coverage

| Module                    | Statements | Missed | Coverage |
| ------------------------- | ---------: | -----: | -------: |
| dependencies.py           |         10 |      0 |     100% |
| exceptions.py             |          4 |      0 |     100% |
| main.py                   |          7 |      0 |     100% |
| application_repository.py |         47 |      0 |     100% |
| base.py                   |          3 |      0 |     100% |
| applications.py           |         42 |      0 |     100% |
| application.py            |         25 |      0 |     100% |
| application_service.py    |         28 |      0 |     100% |
| Total                     |        166 |      0 |     100% |

Test execution time: 0.41 seconds.

Coverage applies to the app package and does not include
standalone exercises.

These results represent reported statement coverage,
not exhaustive branch coverage or proof that the
application is bug-free.

### Day 6 Verification

- PostgreSQL constraint tests: 11 of 11 passed in the user-confirmed run.
- Python suite: 133 tests passed with 100% statement coverage for the
  `app` package in the reported local run.

## Development Milestones

| Day | Milestone                                       | Passing Tests |
| --- | ----------------------------------------------- | ------------: |
| 3   | Layered architecture and business logic         |           123 |
| 4   | Dependency injection and dependency lifetimes   |           128 |
| 5   | Repository abstraction and dependency inversion |           133 |
| 6   | PostgreSQL schema, seed data, and constraint tests | 133 Python + 11 SQL |

## Current Limitations

- Data is stored in memory and lost on application restart.
- Repository state is not shared between worker processes.
- Authentication and authorization are not implemented.
- Concurrent updates are not protected by transactions
  or locks.
- The API has no PostgreSQL-backed repository yet.
- Pagination, filtering, sorting, and search are not
  implemented.
- The repository contract still uses Pydantic schemas
  and dictionaries.

## Planned Improvements

- PostgreSQL integration with the API
- Extend the relational database design as persistence requirements grow
- SQLAlchemy ORM
- Alembic database migrations
- Database transactions
- Indexing and query optimization
- Pagination, filtering, sorting, and search
- JWT authentication
- User-level authorization
- Redis caching
- Background tasks and reminders
- React and TypeScript frontend
- Docker containerization
- CI/CD using GitHub Actions
- Logging and observability
- Performance testing
- Production deployment
