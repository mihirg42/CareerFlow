# CareerFlow

CareerFlow is a RESTful backend platform for managing job applications, tracking application progress, and scheduling interviews.

Built with FastAPI, PostgreSQL, SQLAlchemy, and Alembic, it demonstrates layered architecture, dependency injection, relational database design, atomic transactions, query optimization, server-side pagination, dynamic filtering, and automated testing.

## Project Status

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Tests](https://img.shields.io/badge/Tests-379%20passed-brightgreen)
![Coverage](https://img.shields.io/static/v1?label=Coverage&message=97.48%25&color=brightgreen)

| Metric | Result |
|---|---:|
| Development milestone | Day 13 — Pagination, Filtering, Sorting and Search |
| REST API endpoints | 15 |
| Database tables | 5 |
| PostgreSQL ENUM types | 3 |
| Alembic migrations | 3 |
| PostgreSQL indexes | 13 (including Alembic version index) |
| Passing Python tests | 379 |
| Statement coverage | 97.48% |
| Failed or skipped tests | 0 |
| Latest regression execution time | 12.73 seconds |

## Features

### Application Management

- Create, retrieve, update, and delete job applications.
- Track application status and maintain status history.
- Enforce valid application status transitions.
- Store company information, job URLs, salary expectations, and notes.
- Retrieve user-scoped application records.
- Server-side pagination with configurable page sizes.
- Filter applications by status, company ID, and applied date ranges.
- Case-insensitive search across job titles and company names.
- Combine multiple filters with search and sorting.
- Sort applications by ID, applied date, creation timestamp, update timestamp, and expected salary.
- Deterministic sorting using ID-based tie-breaking.
- Place NULL salaries last in both sorting directions.
- Return filtered totals and pagination metadata.
- Treat SQL wildcard characters as literal search characters.

### Interview Management

- Manage multiple interview rounds per application.
- Track schedules, interview types, statuses, and feedback.
- Prevent duplicate interview rounds and invalid schedules.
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
- Workload-oriented B-tree indexes.
- PostgreSQL execution-plan benchmarking.
- Database-side filtering, sorting, and pagination.
- Parameterized SQL queries and validated query parameters.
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
| Router | HTTP requests, validation, responses, and error handling |
| Service | Business rules and workflow orchestration |
| Repository | Persistence abstraction, filtering, sorting, and data access |
| Schema | Input validation, serialization, and pagination metadata |
| ORM | Object mapping, relationships, and SQL execution |
| Database | Durable storage and relational integrity |

Services depend on abstract repository interfaces rather than concrete implementations, enabling isolated testing and interchangeable persistence layers.

## Project Structure

```text
CareerFlow/
├── app/
│   ├── db/
│   ├── models/
│   ├── repositories/
│   │   ├── base.py
│   │   ├── application_repository.py
│   │   ├── interview_repository.py
│   │   ├── postgres_application_repository.py
│   │   └── postgres_interview_repository.py
│   ├── routers/
│   │   ├── applications.py
│   │   └── interviews.py
│   ├── schemas/
│   │   ├── application.py
│   │   └── interview.py
│   ├── services/
│   │   ├── application_service.py
│   │   └── interview_service.py
│   ├── dependencies.py
│   ├── exceptions.py
│   └── main.py
├── alembic/
├── database/
├── exercises/
│   ├── day11_transactions.py
│   ├── day12_indexes.sql
│   └── day12_index_results.md
├── tests/
│   ├── integration/
│   │   ├── test_application_listing.py
│   │   ├── test_indexes.py
│   │   ├── test_migrations.py
│   │   ├── test_postgres_api.py
│   │   ├── test_postgres_application_repository.py
│   │   ├── test_postgres_interview_repository.py
│   │   ├── test_relationships.py
│   │   ├── test_session.py
│   │   └── test_transactions.py
│   ├── conftest.py
│   ├── test_application_pagination.py
│   ├── test_application_repository.py
│   ├── test_application_service.py
│   ├── test_applications.py
│   ├── test_dependencies.py
│   ├── test_interview_repository.py
│   ├── test_interview_service.py
│   ├── test_interviews.py
│   └── test_repository_abstraction.py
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

The schema uses:

- Database-generated identities.
- Native PostgreSQL ENUMs.
- Foreign key constraints.
- UNIQUE constraints.
- CHECK constraints.
- Timezone-aware timestamps.
- Composite and single-column indexes.
- Cascading deletion.

Application deletion cascades to interviews and status history. User and company deletion is restricted while dependent applications exist.

Application priority is currently supported at the database and ORM layers.

## API Reference

### Applications

| Method | Endpoint | Description | Success |
|---|---|---|---:|
| GET | `/applications` | List applications with pagination, filtering, sorting, and search | 200 |
| GET | `/applications/{id}` | Retrieve an application | 200 |
| POST | `/applications` | Create an application | 201 |
| PUT | `/applications/{id}` | Update an application | 200 |
| PATCH | `/applications/{id}/status` | Update application status | 200 |
| DELETE | `/applications/{id}` | Delete an application | 204 |

### Interviews

| Method | Endpoint | Description | Success |
|---|---|---|---:|
| GET | `/interviews` | List interviews | 200 |
| GET | `/interviews/{id}` | Retrieve an interview | 200 |
| GET | `/applications/{id}/interviews` | List interviews for an application | 200 |
| POST | `/interviews` | Create an interview | 201 |
| PUT | `/interviews/{id}` | Update an interview | 200 |
| PATCH | `/interviews/{id}/status` | Update interview status | 200 |
| DELETE | `/interviews/{id}` | Delete an interview | 204 |
| POST | `/applications/{id}/schedule-interview` | Atomically schedule an interview | 201 |

### General

| Method | Endpoint | Description | Success |
|---|---|---|---:|
| GET | `/health` | Application health check | 200 |

### Error Responses

| Status | Meaning |
|---|---|
| 404 | Resource not found |
| 409 | Business rule violation or duplicate interview round |
| 422 | Invalid request data, query parameters, or interview schedule |

## Application Listing API

The application listing endpoint supports server-side pagination, filtering, sorting, and case-insensitive search.

```http
GET /applications
```

### Query Parameters

| Parameter | Type | Default | Constraints |
|---|---|---|---|
| `page` | Integer | `1` | Greater than or equal to 1 |
| `page_size` | Integer | `20` | Between 1 and 100 |
| `status` | Enum | None | Valid application status |
| `company_id` | Integer | None | Positive integer |
| `applied_from` | Date | None | Inclusive lower date bound |
| `applied_to` | Date | None | Inclusive upper date bound |
| `search` | String | None | 1–100 characters after trimming |
| `sort_by` | Enum | `id` | Supported sorting field |
| `sort_order` | Enum | `asc` | `asc` or `desc` |

Date parameters use the ISO 8601 `YYYY-MM-DD` format.

### Supported Application Statuses

- `APPLIED`
- `SHORTLISTED`
- `INTERVIEW`
- `OFFERED`
- `REJECTED`
- `WITHDRAWN`

### Supported Sorting Fields

| Field | Description |
|---|---|
| `id` | Application identifier |
| `applied_date` | Date the application was submitted |
| `created_at` | Record creation timestamp |
| `updated_at` | Most recent update timestamp |
| `salary_expected` | Expected salary |

### Pagination

Retrieve the first page using default settings:

```http
GET /applications
```

Retrieve the second page with ten applications per page:

```http
GET /applications?page=2&page_size=10
```

Retrieve up to 100 applications:

```http
GET /applications?page_size=100
```

Pagination uses the following offset calculation:

```python
offset = (page - 1) * page_size
```

PostgreSQL applies `LIMIT` and `OFFSET` directly to the database query.

### Filtering

Filter by application status:

```http
GET /applications?status=SHORTLISTED
```

Filter by company:

```http
GET /applications?company_id=5
```

Filter by an inclusive date range:

```http
GET /applications?applied_from=2026-01-01&applied_to=2026-12-31
```

Combine multiple filters:

```http
GET /applications?status=APPLIED&company_id=5
```

All supplied filters are combined using logical AND.

### Searching

Search across application job titles and company names:

```http
GET /applications?search=python
```

Search is case-insensitive and performs substring matching.

For example, searching for `python` can match:

- Python Developer
- Senior Python Engineer
- Python Software Solutions

Leading and trailing whitespace is removed before validation.

Whitespace-only search strings are rejected.

SQL wildcard characters such as `%` and `_` are treated as literal characters rather than wildcard operators.

For example, the following request searches for a literal percentage character:

```http
GET /applications?search=%25
```

### Sorting

Retrieve the most recently submitted applications:

```http
GET /applications?sort_by=applied_date&sort_order=desc
```

Sort applications by expected salary:

```http
GET /applications?sort_by=salary_expected&sort_order=desc
```

When multiple applications have the same primary sorting value, their IDs are used as a secondary sorting key in the same direction.

For example:

```sql
ORDER BY applied_date DESC, id DESC
```

This provides deterministic ordering when the underlying dataset remains unchanged.

Applications with NULL expected salaries appear last in both ascending and descending salary ordering.

### Combined Query

Pagination, filtering, searching, and sorting can be used together:

```http
GET /applications?page=1&page_size=10&status=APPLIED&search=python&sort_by=applied_date&sort_order=desc
```

### Response Format

Example response:

```json
{
    "items": [
        {
            "id": 42,
            "company_name": "Microsoft",
            "job_title": "Backend Engineer",
            "job_url": "https://example.com/jobs/42",
            "status": "APPLIED",
            "applied_date": "2026-12-15",
            "salary_expected": 1500000,
            "notes": "Applied through the company website",
            "created_at": "2026-12-15T10:30:00+05:30",
            "updated_at": "2026-12-15T10:30:00+05:30"
        }
    ],
    "total": 3,
    "page": 1,
    "page_size": 1,
    "total_pages": 3,
    "has_next": true,
    "has_previous": false
}
```

### Pagination Metadata

| Field | Description |
|---|---|
| `items` | Applications returned on the requested page |
| `total` | Total number of applications matching all filters |
| `page` | Requested page number |
| `page_size` | Maximum number of records per page |
| `total_pages` | Number of pages required for all matching records |
| `has_next` | Whether another page exists after the requested page |
| `has_previous` | Whether a previous page is available |

The total is calculated before pagination and includes only records matching the supplied filters and ownership conditions.

Pagination metadata is derived using Pydantic computed fields.

The total number of pages is calculated using integer ceiling division:

```python
total_pages = (total + page_size - 1) // page_size
```

### Empty Results

A query with no matching applications returns HTTP 200:

```json
{
    "items": [],
    "total": 0,
    "page": 1,
    "page_size": 20,
    "total_pages": 0,
    "has_next": false,
    "has_previous": false
}
```

Requesting a page beyond the available results also returns HTTP 200 with an empty `items` array while preserving the filtered total.

### Query Validation

Invalid query parameters return HTTP 422.

Examples include:

```http
GET /applications?page=0
GET /applications?page_size=101
GET /applications?status=INVALID
GET /applications?company_id=-1
GET /applications?sort_by=unknown
GET /applications?sort_order=random
GET /applications?applied_from=2026-12-31&applied_to=2026-01-01
```

Validation is performed using a Pydantic query parameter model.

### API Compatibility

**Breaking change:** Beginning with Day 13, `GET /applications` returns a paginated response object instead of a plain JSON array.

Previous response:

```json
[
    {
        "id": 1,
        "company_name": "Microsoft"
    }
]
```

New response structure:

```json
{
    "items": [],
    "total": 0,
    "page": 1,
    "page_size": 20,
    "total_pages": 0,
    "has_next": false,
    "has_previous": false
}
```

The previous response example is abbreviated to illustrate the structural change.

Other application CRUD endpoints retain their existing response contracts.

## Application Query Architecture

```mermaid
flowchart TD
    A[HTTP GET Request] --> B[Pydantic Query Validation]
    B --> C[Application Router]
    C --> D[Application Service]
    D --> E[Repository Interface]
    E --> F[PostgreSQL Repository]
    E --> G[In-Memory Repository]
    F --> H[Apply Ownership and Filters]
    H --> I[Filtered COUNT Query]
    H --> J[Ordered Data Query]
    J --> K[Apply LIMIT and OFFSET]
    I --> L[Items and Total]
    K --> L
    G --> L
    L --> M[Paginated Response]
```

### PostgreSQL Query Execution

The PostgreSQL application repository performs filtering, searching, sorting, and pagination at the database level.

The listing operation follows these steps:

1. Apply the configured user's ownership condition.
2. Build optional filtering conditions.
3. Add case-insensitive search conditions.
4. Execute a filtered COUNT query.
5. Construct the application retrieval query.
6. Apply deterministic sorting.
7. Apply LIMIT and OFFSET.
8. Retrieve matching application and company information.
9. Return the paginated records and filtered total.

Conceptually, the data query resembles:

```sql
SELECT applications.*
FROM applications
WHERE user_id = :user_id
  AND status = :status
ORDER BY applied_date DESC, id DESC
LIMIT :page_size
OFFSET :offset;
```

The corresponding count query uses the same ownership and filtering conditions:

```sql
SELECT COUNT(*)
FROM applications
WHERE user_id = :user_id
  AND status = :status;
```

These queries are simplified illustrations. Actual SQL is generated through SQLAlchemy.

### Query Security

The listing implementation uses:

- Validated query parameters.
- Enum-based sorting field restrictions.
- Parameterized SQL expressions.
- Literal substring matching.
- User-scoped database queries.

Client-supplied sorting fields are restricted to supported application columns.

Search input is not directly interpolated into raw SQL.

Ownership conditions are applied to both the data query and count query to prevent other users' records from contributing to listing results or pagination totals.

Authentication is not yet implemented; ownership currently relies on the configured development user.

### Repository Abstraction

The application repository listing contract returns:

```python
tuple[list[dict], int]
```

The tuple contains:

1. Applications matching the requested page.
2. Total applications matching the filters before pagination.

The PostgreSQL repository performs query operations in the database.

The in-memory repository performs equivalent operations on Python collections.

This separation allows the service and router to remain independent of the persistence implementation.

### Query Complexity

For the in-memory repository, filtering requires scanning stored applications, while general sorting requires up to O(n log n) time for n matching records.

PostgreSQL query performance depends on:

- Available indexes.
- Filter selectivity.
- Requested ordering.
- Offset depth.
- Table size.
- PostgreSQL planner decisions.
- Cache and database configuration.

Database-side pagination avoids transferring the entire application dataset into the application process.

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

PostgreSQL transactions provide ACID guarantees under the configured database settings:

- Atomicity
- Consistency
- Isolation
- Durability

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

If any operation fails, all uncommitted changes are rolled back.

Applications already in INTERVIEW can receive additional rounds without redundant status history.

The existing `POST /interviews` endpoint retains its original behavior and does not automatically update application status.

FastAPI path validation uses:

```python
Annotated[int, Path(gt=0)]
```

Zero, negative, and non-integer scheduling application IDs return HTTP 422.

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

Eager loading avoids issuing an additional company retrieval query for each application returned by the listing endpoint.

## Database Indexing and Benchmarks

Day 12 adds four non-unique PostgreSQL B-tree indexes through SQLAlchemy metadata and Alembic revision `7b71f9b5c51a`.

| Index | Columns | Purpose |
|---|---|---|
| `ix_applications_user_id_id` | `(user_id, id)` | User-scoped listing in ID order |
| `ix_applications_user_id_status` | `(user_id, status)` | User-scoped status filtering |
| `ix_applications_company_id` | `(company_id)` | Company filtering and referencing foreign key checks |
| `ix_application_status_history_application_id` | `(application_id)` | History retrieval and cascading deletion |

The existing unique interview index on `(application_id, round_number)` supports application-scoped interview lookups.

A standalone `user_id` index and additional chronological interview indexes are deferred until workload measurements justify them.

### Day 12 Benchmark Setup

- 100,000 synthetic application records in a temporary table.
- 1,000 users, 100 companies, and all six application statuses.
- Deterministic applied dates across 2025 and varied salary values.
- `EXPLAIN (ANALYZE, BUFFERS)` for actual plans and execution measurements.
- Dedicated `careerflow_test` database and a single connection.

### Observed PostgreSQL Performance

| Experiment | Before (ms) | After (ms) | Observed Result |
|---|---:|---:|---|
| A — Indexed user lookup | 14.558 | 0.138 | Sequential scan replaced by bitmap scan; 99.05% lower execution time |
| C — User and WITHDRAWN status | 0.097 | 0.048 | Composite index reduces heap blocks from 100 to 34; 50.52% lower execution time |
| D — Ordered top 10 | 0.118 | 0.045 | Composite date index removes explicit sort; 61.86% lower execution time |
| E — Indexed-column retrieval | 0.052 | 0.015 | VACUUM enables index-only scan with zero heap fetches; 71.15% lower execution time |
| F — Insert 10,000 rows | 8.738 | 30.486 | Four additional benchmark indexes increase INSERT execution time by 248.89% |

Experiment B returned 100 rows using a bitmap scan (0.052 ms) and 90,000 rows using a sequential scan (13.854 ms).

This demonstrates selectivity-dependent plan selection, not a speedup between equivalent queries.

In Experiment F, index storage increased from 2,208 kB to 6,480 kB.

The four experimental secondary indexes differ from the four deployed CareerFlow indexes. The INSERT benchmark excludes commit latency.

### Day 12 Benchmark Limitations

These are single-run local observations, not five-run medians or production latency guarantees.

The synthetic dataset correlates user ID and status.

Experiment C's reversed-column configuration used `APPLIED` rather than `WITHDRAWN`, so its timing is not directly comparable with configurations 1 and 2.

Consistent predicates and repeated trials are required for rigorous comparisons.

Run from the project root:

```bash
psql -X -h localhost -U careerflow_user \
    -d careerflow_test \
    -v ON_ERROR_STOP=1 \
    -f exercises/day12_indexes.sql
```

Detailed measurements: [Day 12 index results](exercises/day12_index_results.md).

## Pagination Performance Benchmarks

Day 13 evaluates the performance characteristics of offset-based and cursor-based pagination using PostgreSQL.

### Benchmark Setup

- 100,000 synthetic application records.
- 10 distinct users.
- 100 distinct companies.
- Six application statuses.
- 10,000 application records belonging to the benchmark user.
- Temporary tables and a dedicated test database.
- B-tree indexes supporting user-scoped application retrieval.
- Five measured executions per pagination strategy.
- Warm-up executions before measurements.
- Alternating execution order to reduce measurement bias.
- `EXPLAIN (ANALYZE, BUFFERS)` for query execution analysis.

### Offset-Based Pagination

Offset pagination retrieves records after skipping a specified number of matching rows.

```sql
SELECT *
FROM applications
WHERE user_id = 42
ORDER BY id
LIMIT 20 OFFSET 8000;
```

Advantages:

- Simple API contract.
- Supports direct page navigation.
- Easy integration with page-number-based user interfaces.
- Supports total page calculations.

Limitations:

- Large offsets require PostgreSQL to process and discard preceding records.
- Execution time can increase with page depth.
- Concurrent inserts and deletions can shift records between pages.

### Cursor-Based Pagination

Cursor pagination retrieves records relative to a previously observed sorting key.

```sql
SELECT *
FROM applications
WHERE user_id = 42
  AND id > 79993
ORDER BY id
LIMIT 20;
```

Advantages:

- Can use indexed range scans.
- Avoids processing large numbers of preceding records.
- Suitable for sequential navigation through large datasets.

Limitations:

- Does not naturally support arbitrary page-number navigation.
- Requires cursor management.
- Composite sorting requires additional cursor values and comparison logic.
- Does not independently guarantee a stable snapshot across requests.

Cursor pagination was evaluated experimentally but is not currently exposed through the CareerFlow API.

### Observed Performance

| Pagination Strategy | Median Execution Time | Buffer Hits |
|---|---:|---:|
| Shallow OFFSET | 0.088 ms | 4 |
| Deep OFFSET | 13.637 ms | 1037 |
| Cursor pagination | 0.111 ms | 6 |

Execution times represent five-run medians.

Buffer hits represent the first measured execution for each strategy.

### Benchmark Findings

- Deep OFFSET was approximately 155 times slower than shallow OFFSET.
- Cursor pagination reduced observed execution time by approximately 99.19% compared with deep OFFSET.
- Deep OFFSET and cursor pagination returned identical records in the benchmark.
- Deep OFFSET required substantially more buffer accesses.
- Cursor pagination demonstrated the benefit of indexed range retrieval for deep sequential navigation.

### Deterministic Ordering Experiment

Ordering exclusively by a non-unique field can produce ambiguous ordering among records sharing the same value.

For example:

```sql
ORDER BY applied_date
```

The experiment observed seven overlapping application IDs between pages when sorting by a non-unique applied date.

Adding a unique secondary sorting key resolved the observed overlap in the static benchmark dataset:

```sql
ORDER BY applied_date, id
```

CareerFlow applies ID-based tie-breaking when sorting by non-unique application fields.

Deterministic ordering does not prevent page shifts caused by concurrent modifications to the underlying dataset.

### Filtered Pagination Experiment

An additional experiment combined:

- User ownership.
- Application status.
- Company ID.
- Inclusive applied date ranges.
- Deterministic descending date and ID ordering.
- Pagination.

The experiment produced:

| Metric | Result |
|---|---:|
| Matching applications | 17 |
| Page size | 5 |
| Total pages | 4 |

This demonstrates why pagination totals must be calculated after filtering but before applying LIMIT and OFFSET.

### Day 13 Benchmark Limitations

- Measurements use synthetic data rather than production traffic.
- Data distribution and index selectivity affect query performance.
- Execution times depend on hardware, PostgreSQL configuration, and caching.
- The benchmark does not measure complete HTTP request latency.
- Separate count-query overhead is not represented by the pagination timings.
- Results do not establish production performance guarantees.

Offset pagination remains the current API implementation because it supports straightforward page-number navigation.

Cursor pagination may be introduced for workloads requiring efficient traversal of large datasets.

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

Create a PostgreSQL role and three separate databases using an administrative account.

Run CREATE DATABASE statements outside an explicit transaction.

```sql
CREATE ROLE careerflow_user
WITH LOGIN PASSWORD 'your_password';

CREATE DATABASE careerflow
OWNER careerflow_user;

CREATE DATABASE careerflow_test
OWNER careerflow_user;

CREATE DATABASE careerflow_migration_test
OWNER careerflow_user;
```

| Database | Purpose |
|---|---|
| `careerflow` | Development |
| `careerflow_test` | Integration, transaction, index, and pagination testing |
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

Replace example credentials with valid local values.

URL-encode reserved characters in the test connection URL as necessary.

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

Retrieve the user ID:

```sql
SELECT id
FROM users
WHERE email = 'developer@example.com';
```

Set `DEV_USER_ID` to the returned value.

Authentication is not yet implemented. The placeholder password hash is for local development only.

### Start the Application

```bash
uv run uvicorn app.main:app --reload
```

Available interfaces:

| Interface | Address |
|---|---|
| API | http://127.0.0.1:8000 |
| Swagger UI | http://127.0.0.1:8000/docs |
| ReDoc | http://127.0.0.1:8000/redoc |

### Example API Requests

Create an application:

```bash
curl -X POST "http://127.0.0.1:8000/applications" \
    -H "Content-Type: application/json" \
    -d '{
        "company_name": "Microsoft",
        "job_title": "Backend Engineer",
        "applied_date": "2026-12-15",
        "salary_expected": 1500000
    }'
```

Retrieve paginated applications:

```bash
curl "http://127.0.0.1:8000/applications?page=1&page_size=10"
```

Filter and sort applications:

```bash
curl "http://127.0.0.1:8000/applications?status=APPLIED&sort_by=applied_date&sort_order=desc"
```

Search applications:

```bash
curl "http://127.0.0.1:8000/applications?search=backend"
```

## Database Migrations

| Revision | Purpose |
|---|---|
| `8ef9ff3bc698` | Initial database schema |
| `1b175e72bdb1` | Application priority column |
| `7b71f9b5c51a` | Four query optimization indexes |

### Migration Commands

```bash
# Upgrade to the latest revision
uv run alembic upgrade head

# Display the current revision
uv run alembic current

# Display migration history
uv run alembic history

# Check for schema differences
uv run alembic check

# Generate a migration
uv run alembic revision --autogenerate -m "description"
```

Migration tests verify:

- Upgrades and downgrades.
- Schema reconstruction.
- Database constraints.
- Index definitions.
- Metadata consistency.
- Preservation of existing data.

## Testing

CareerFlow uses pytest for automated testing.

The test suite includes:

- Unit tests.
- API integration tests.
- Repository abstraction tests.
- PostgreSQL integration tests.
- Database relationship tests.
- Transaction tests.
- Migration tests.
- Index tests.
- Pagination and query validation tests.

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

# Application pagination tests
uv run pytest tests/test_application_pagination.py -v

# PostgreSQL application listing tests
uv run pytest tests/integration/test_application_listing.py -v

# Transaction integration tests
uv run pytest tests/integration/test_transactions.py -v

# Index integration tests
uv run pytest tests/integration/test_indexes.py -v

# Migration tests
uv run pytest tests/integration/test_migrations.py -v

# Collect tests without executing them
uv run pytest --collect-only -q
```

Integration tests require a configured `TEST_DATABASE_URL` and migrated test databases.

Run tests sequentially when using shared disposable databases.

### Application Listing Testing

Day 13 introduces 80 additional collected test cases across two dedicated test modules.

| Test Module | Cases |
|---|---:|
| `tests/test_application_pagination.py` | 31 |
| `tests/integration/test_application_listing.py` | 49 |
| **Total** | **80** |

The listing test suite targets the following behaviors:

#### Pagination

- Default pagination settings.
- Custom page sizes.
- First, intermediate, and last pages.
- Partial final pages.
- Empty datasets.
- Out-of-range pages.
- Filtered totals.
- Pagination metadata.
- Page boundaries.

#### Filtering

- Application status.
- Company ID.
- Inclusive applied date ranges.
- Combined filtering conditions.
- Filters returning no matching records.

#### Sorting

- Supported sorting fields.
- Ascending and descending ordering.
- Deterministic ID tie-breaking.
- NULL salary handling.
- Sorting before pagination.

#### Searching

- Job title matching.
- Company name matching.
- Case-insensitive matching.
- Search whitespace handling.
- Literal wildcard matching.
- Combined search and filtering.

#### Validation

- Invalid page numbers.
- Invalid page sizes.
- Invalid statuses.
- Invalid company IDs.
- Invalid date ranges.
- Invalid search lengths.
- Invalid sorting parameters.

#### Repository Behavior

- User ownership isolation.
- Filtered count isolation.
- In-memory and PostgreSQL repository consistency.
- Preservation of existing repository behavior.

Existing tests were adapted to accommodate the paginated application listing contract.

### Transaction Testing

The transaction suite contains 29 collected test cases covering:

- Commit and rollback.
- Cross-Session visibility.
- Transaction context managers.
- Integrity-error recovery.
- SAVEPOINTs.
- Application and company creation rollback.
- Status history rollback.
- Application deletion rollback.
- Atomic interview scheduling.
- Duplicate interview rounds.
- Request validation.
- Ownership isolation.

Failure injection uses pytest monkeypatching to raise exceptions after real database operations.

Rollback is handled by the actual request dependency and verified through independent Sessions.

### Index and Migration Testing

Day 12 adds 16 index integration cases and four migration cases covering:

- Index existence.
- Column order.
- Non-unique B-tree definitions.
- Existing constraints.
- Absence of a redundant standalone user index.
- Repository correctness.
- Invalid scheduling path IDs.

Migration tests exercise index upgrade, downgrade, re-upgrade, metadata consistency, and data preservation across all five application tables.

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

Latest reported local Python regression:

**379 passed in 12.73 seconds, with zero failures or skips.**

### Test Distribution

| Test Module | Passing Tests |
|---|---:|
| PostgreSQL application listing | 49 |
| Database indexes | 16 |
| Database migrations | 18 |
| PostgreSQL API | 4 |
| PostgreSQL application repository | 12 |
| PostgreSQL interview repository | 12 |
| ORM relationships | 20 |
| Database Session | 6 |
| Transactions | 29 |
| Application pagination | 31 |
| Application repository | 10 |
| Application service | 79 |
| Application API | 34 |
| Dependencies | 4 |
| Interview repository | 11 |
| Interview service | 15 |
| Interview API | 24 |
| Repository abstraction | 5 |
| **Total** | **379** |

### Coverage Summary

| Metric | Result |
|---|---:|
| Passing tests | 379 |
| Failed tests | 0 |
| Skipped tests | 0 |
| Executable statements | 834 |
| Covered statements | 813 |
| Uncovered statements | 21 |
| Statement coverage | 97.48% |
| Execution time | 12.73 seconds |

### Coverage by Component

| Component | Coverage |
|---|---:|
| Database configuration | 91% |
| Database Session management | 100% |
| Dependency injection | 96% |
| ORM models | 100% |
| In-memory application repository | 100% |
| In-memory interview repository | 100% |
| PostgreSQL application repository | 100% |
| PostgreSQL interview repository | 99% |
| Application router | 100% |
| Interview router | 83% |
| Application schemas | 97% |
| Interview schemas | 100% |
| Application service | 100% |
| Interview service | 96% |
| **Overall** | **97.48%** |

Coverage is measured at the statement level. High statement coverage does not independently guarantee complete branch coverage or behavioral correctness.

### Day 11 — Final Verification

Day 11 established:

- 279 passing Python tests.
- 29 transaction test cases.
- 97.26% statement coverage.
- 16/16 SQL constraint tests.
- 3/3 Alembic consistency checks.
- Six successful transaction experiments.

[Day 11 implementation](https://github.com/mihirg42/CareerFlow/commit/914ada971ae4a57056253be9b9eb9e5daf995d00)

### Day 12 — Database Indexing

| Verification | Result |
|---|---:|
| Python regression | 299/299 passed |
| New index and migration tests | 20/20 passed |
| SQL constraint tests | 16/16 passed |
| Alembic consistency checks | 3/3 passed |
| Failed or skipped tests | 0 |
| New indexes | 4 |
| Statement coverage | 711/731 (97.26%) |

[Day 12 implementation](https://github.com/mihirg42/CareerFlow/commit/8320d2c062153846dce4c1624716e872d4a95b11)

### Day 13 — Application Listing

| Verification | Result |
|---|---:|
| Python regression | 379/379 passed |
| Additional collected tests | 80 |
| PostgreSQL application listing tests | 49/49 passed |
| Application pagination tests | 31/31 passed |
| Index integration tests | 16/16 passed |
| Migration tests | 18/18 passed |
| Failed or skipped tests | 0 |
| Statement coverage | 813/834 (97.48%) |
| Regression execution time | 12.73 seconds |

### Day 12 vs Day 13

| Metric | Day 12 | Day 13 |
|---|---:|---:|
| Passing tests | 299 | 379 |
| Executable statements | 731 | 834 |
| Covered statements | 711 | 813 |
| Uncovered statements | 20 | 21 |
| Statement coverage | 97.26% | 97.48% |

Day 13 increased the test count by approximately 26.76% while maintaining statement coverage above 97%.

Results represent reported local verification. Separate SQL constraint tests and Alembic consistency command results remain recorded under their last verified milestone.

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
| 12 | Database indexing and query optimization | 299 |
| 13 | Pagination, filtering, sorting, and search | 379 |

## Current Limitations

- Authentication and authorization are not yet implemented.
- Requests use a configured development user.
- Concurrent status transitions require additional concurrency control.
- Application priority is not exposed through the API.
- Deep offset pagination can become increasingly expensive.
- Cursor-based pagination is not currently exposed through the API.
- Concurrent inserts and deletions can affect offset-based page consistency.
- Separate data and count queries may observe different committed data under PostgreSQL's default READ COMMITTED isolation level.
- Case-insensitive substring searches may become expensive on large datasets.
- Dedicated full-text or trigram search indexes are not implemented.
- Benchmark results are based on synthetic local workloads.
- Database health monitoring is not implemented.
- The application is not yet production-ready.

## Roadmap

### Backend Foundations

- [x] REST API development
- [x] Layered architecture
- [x] Dependency injection
- [x] Repository abstraction
- [x] PostgreSQL database design
- [x] SQLAlchemy persistence
- [x] Alembic migrations
- [x] ORM relationships and eager loading
- [x] Atomic transactions and failure injection
- [x] Database indexing and query optimization
- [x] Server-side pagination
- [x] Dynamic filtering
- [x] Deterministic sorting
- [x] Case-insensitive search
- [x] Query parameter validation

### Security and Reliability

- [ ] JWT authentication
- [ ] Authorization and authenticated user ownership
- [ ] Password hashing
- [ ] Concurrency control
- [ ] Rate limiting
- [ ] Structured logging
- [ ] Observability and monitoring

### Performance and Infrastructure

- [ ] Redis caching
- [ ] Background jobs
- [ ] Interview reminders
- [ ] Docker containerization
- [ ] CI/CD with GitHub Actions
- [ ] Production deployment

### Frontend

- [ ] React and TypeScript frontend
- [ ] Application dashboard
- [ ] Interview calendar
- [ ] Application analytics

## Author

**Mihir Gupta**

B.Tech, Electrical Engineering
Indian Institute of Technology Kanpur

[GitHub](https://github.com/mihirg42)

CareerFlow is being developed as part of a 90-day intensive Software Engineering, AI Engineering, and Machine Learning Engineering curriculum.