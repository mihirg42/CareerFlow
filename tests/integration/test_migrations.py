from pathlib import Path

import pytest
import sqlalchemy as sa

from alembic import command
from alembic.config import Config
from alembic.migration import MigrationContext
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.pool import NullPool

from app.db.config import get_database_url

INITIAL_REVISION = "8ef9ff3bc698"
PRIORITY_REVISION = "1b175e72bdb1"
INDEX_REVISION = "7b71f9b5c51a"

MIGRATION_DATABASE = "careerflow_migration_test"

PROJECT_ROOT = Path(__file__).resolve().parents[2]

EXPECTED_TABLES = {
    "users",
    "companies",
    "applications",
    "application_status_history",
    "interviews",
}

EXPECTED_ENUMS = {
    "application_status": [
        "APPLIED",
        "SHORTLISTED",
        "INTERVIEW",
        "OFFERED",
        "REJECTED",
        "WITHDRAWN",
    ],
    "interview_type": [
        "HR",
        "TECHNICAL",
        "MANAGERIAL",
        "SYSTEM_DESIGN",
        "OTHER",
    ],
    "interview_status": [
        "SCHEDULED",
        "COMPLETED",
        "CANCELLED",
    ],
}


# ==========================================
# Helper functions
# ==========================================


def get_current_revision(engine):
    with engine.connect() as connection:
        context = MigrationContext.configure(connection)
        return context.get_current_revision()


def get_application_columns(engine):
    return {
        column["name"]: column for column in inspect(engine).get_columns("applications")
    }


def get_database_enums(engine):
    return {
        enum["name"]: enum["labels"]
        for enum in inspect(engine).get_enums(schema="public")
    }


def get_application(engine, application_id):
    with engine.connect() as connection:
        result = connection.execute(
            text("""
                SELECT *
                FROM applications
                WHERE id = :application_id
                """),
            {"application_id": application_id},
        )

        return dict(result.mappings().one())


def insert_application(engine):
    # Raw SQL is used because the latest ORM model
    # contains columns absent from older revisions.

    with engine.begin() as connection:
        user_id = connection.execute(text("""
                INSERT INTO users (
                    email,
                    password_hash,
                    full_name
                )
                VALUES (
                    'migration@example.com',
                    'test-only',
                    'Migration Test User'
                )
                RETURNING id
                """)).scalar_one()

        company_id = connection.execute(text("""
                INSERT INTO companies (name)
                VALUES ('Migration Test Company')
                RETURNING id
                """)).scalar_one()

        application_id = connection.execute(
            text("""
                INSERT INTO applications (
                    user_id,
                    company_id,
                    job_title,
                    applied_date,
                    salary_expected,
                    notes
                )
                VALUES (
                    :user_id,
                    :company_id,
                    'Backend Engineer',
                    CURRENT_DATE,
                    1200000,
                    'Migration preservation test'
                )
                RETURNING id
                """),
            {
                "user_id": user_id,
                "company_id": company_id,
            },
        ).scalar_one()

    return application_id


# ==========================================
# Fixtures
# ==========================================


@pytest.fixture
def migration_config(monkeypatch):
    monkeypatch.setenv(
        "DB_NAME",
        MIGRATION_DATABASE,
    )

    config = Config(str(PROJECT_ROOT / "alembic.ini"))

    return config


@pytest.fixture
def migration_engine(migration_config):
    url = get_database_url()

    # Fail before connecting if the configured
    # database is not the dedicated test database.
    if url.get_backend_name() != "postgresql" or url.database != MIGRATION_DATABASE:
        raise RuntimeError(
            "Migration tests require careerflow_migration_test PostgreSQL database"
        )

    engine = create_engine(
        url,
        poolclass=NullPool,
    )

    try:
        # Independently verify the actual connection.
        with engine.connect() as connection:
            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

            if database_name != MIGRATION_DATABASE:
                raise RuntimeError("Unsafe migration database")

        yield engine

    finally:
        engine.dispose()


@pytest.fixture
def clean_migration_db(
    migration_config,
    migration_engine,
):
    # Ensure the database is in a known migration state
    # before performing destructive operations.

    revision = get_current_revision(migration_engine)

    if revision not in {
        None,
        INITIAL_REVISION,
        PRIORITY_REVISION,
        INDEX_REVISION,
    }:
        raise RuntimeError(f"Unexpected migration revision: {revision}")
    if revision is None:
        existing_tables = set(inspect(migration_engine).get_table_names())

        existing_enums = set(get_database_enums(migration_engine))

        if EXPECTED_TABLES & existing_tables or set(EXPECTED_ENUMS) & existing_enums:
            raise RuntimeError(
                "Unversioned CareerFlow schema found. "
                "Refusing destructive migration setup."
            )

    else:
        command.downgrade(
            migration_config,
            "base",
        )

    try:
        yield migration_engine

    finally:
        command.downgrade(
            migration_config,
            "base",
        )

        command.upgrade(
            migration_config,
            "head",
        )


@pytest.fixture
def initial_schema(
    migration_config,
    clean_migration_db,
):
    command.upgrade(
        migration_config,
        INITIAL_REVISION,
    )

    return clean_migration_db


@pytest.fixture
def latest_schema(
    migration_config,
    initial_schema,
):
    command.upgrade(
        migration_config,
        "head",
    )

    return initial_schema


# ==========================================
# Test 1: Initial migration creates tables
# ==========================================


def test_initial_migration_creates_tables(initial_schema):
    inspector = inspect(initial_schema)

    tables = set(inspector.get_table_names())

    assert tables == EXPECTED_TABLES | {"alembic_version"}

    assert get_current_revision(initial_schema) == INITIAL_REVISION


# ==========================================
# Test 2: Initial migration creates ENUMs
# ==========================================


def test_initial_migration_creates_enums(initial_schema):
    enums = get_database_enums(initial_schema)

    assert enums == EXPECTED_ENUMS


# ==========================================
# Test 3: Downgrade to base removes schema
# ==========================================


def test_downgrade_base_removes_schema(
    migration_config,
    latest_schema,
):
    command.downgrade(
        migration_config,
        "base",
    )

    inspector = inspect(latest_schema)

    tables = set(inspector.get_table_names())
    enums = get_database_enums(latest_schema)

    assert EXPECTED_TABLES.isdisjoint(tables)

    assert set(EXPECTED_ENUMS).isdisjoint(enums)

    assert get_current_revision(latest_schema) is None


# ==========================================
# Test 4: Priority column definition
# ==========================================


def test_priority_migration_adds_column(latest_schema):
    columns = get_application_columns(latest_schema)

    assert "priority" in columns

    priority = columns["priority"]

    assert isinstance(priority["type"], sa.Integer)
    assert priority["nullable"] is False

    default_expression = priority["default"]

    assert default_expression is not None

    # PostgreSQL supplies the reflected default expression.
    # Evaluate it to verify its actual value.
    with latest_schema.connect() as connection:
        default_value = connection.execute(
            text(f"SELECT {default_expression}")
        ).scalar_one()

    assert default_value == 2

    constraints = inspect(latest_schema).get_check_constraints("applications")

    constraint_names = {constraint["name"] for constraint in constraints}

    assert "chk_applications_priority" in constraint_names

    assert get_current_revision(latest_schema) == INDEX_REVISION


# ==========================================
# Test 5: Upgrade preserves existing data
# ==========================================


def test_priority_migration_preserves_data(
    migration_config,
    initial_schema,
):
    application_id = insert_application(initial_schema)

    original = get_application(
        initial_schema,
        application_id,
    )

    command.upgrade(
        migration_config,
        PRIORITY_REVISION,
    )

    updated = get_application(
        initial_schema,
        application_id,
    )

    assert updated.pop("priority") == 2

    # All original application columns must
    # remain unchanged after the migration.
    assert updated == original


# ==========================================
# Test 6: Priority constraints
# ==========================================


@pytest.mark.parametrize(
    "priority, expected_sqlstate",
    [
        (1, None),
        (2, None),
        (3, None),
        (0, "23514"),
        (4, "23514"),
        (None, "23502"),
    ],
)
def test_priority_constraints(
    latest_schema,
    priority,
    expected_sqlstate,
):
    application_id = insert_application(latest_schema)

    statement = text("""
        UPDATE applications
        SET priority = :priority
        WHERE id = :application_id
        """)

    parameters = {
        "priority": priority,
        "application_id": application_id,
    }

    if expected_sqlstate is None:
        with latest_schema.begin() as connection:
            connection.execute(
                statement,
                parameters,
            )

        application = get_application(
            latest_schema,
            application_id,
        )

        assert application["priority"] == priority

    else:
        with pytest.raises(IntegrityError) as exc_info:
            with latest_schema.begin() as connection:
                connection.execute(
                    statement,
                    parameters,
                )

        error = exc_info.value.orig

        assert error.sqlstate == expected_sqlstate

        if expected_sqlstate == "23514":
            assert error.diag.constraint_name == "chk_applications_priority"

        # The failed transaction must not change
        # the application's existing priority.
        application = get_application(
            latest_schema,
            application_id,
        )

        assert application["priority"] == 2


# ==========================================
# Test 7: Downgrade preserves existing data
# ==========================================


def test_priority_downgrade_preserves_data(
    migration_config,
    initial_schema,
):
    application_id = insert_application(initial_schema)

    original = get_application(
        initial_schema,
        application_id,
    )

    command.upgrade(
        migration_config,
        PRIORITY_REVISION,
    )

    command.downgrade(
        migration_config,
        INITIAL_REVISION,
    )

    columns = get_application_columns(initial_schema)

    assert "priority" not in columns

    application = get_application(
        initial_schema,
        application_id,
    )

    assert application == original

    assert get_current_revision(initial_schema) == INITIAL_REVISION


# ==========================================
# Test 8: Priority migration can be reapplied
# ==========================================


def test_priority_migration_can_be_reapplied(
    migration_config,
    latest_schema,
):
    application_id = insert_application(latest_schema)

    with latest_schema.begin() as connection:
        connection.execute(
            text("""
                UPDATE applications
                SET priority = 3
                WHERE id = :application_id
                """),
            {"application_id": application_id},
        )

    before = get_application(
        latest_schema,
        application_id,
    )

    assert before.pop("priority") == 3

    command.downgrade(
        migration_config,
        INITIAL_REVISION,
    )

    command.upgrade(
        migration_config,
        PRIORITY_REVISION,
    )

    after = get_application(
        latest_schema,
        application_id,
    )

    assert after.pop("priority") == 2

    assert after == before

    assert get_current_revision(latest_schema) == PRIORITY_REVISION


# ==========================================
# Test 9: Full schema reconstruction
# ==========================================


def test_schema_can_be_reconstructed(
    migration_config,
    latest_schema,
):
    command.downgrade(
        migration_config,
        "base",
    )

    command.upgrade(
        migration_config,
        "head",
    )

    tables = set(inspect(latest_schema).get_table_names())

    assert tables == EXPECTED_TABLES | {"alembic_version"}

    assert get_database_enums(latest_schema) == EXPECTED_ENUMS

    assert "priority" in get_application_columns(latest_schema)

    assert get_current_revision(latest_schema) == INDEX_REVISION

    command.check(migration_config)


# ==========================================
# Day 12: Index migration tests
# ==========================================


EXPECTED_OPTIMIZATION_INDEXES = {
    "applications": {
        "ix_applications_company_id": [
            "company_id",
        ],
        "ix_applications_user_id_id": [
            "user_id",
            "id",
        ],
        "ix_applications_user_id_status": [
            "user_id",
            "status",
        ],
    },
    "application_status_history": {
        "ix_application_status_history_application_id": [
            "application_id",
        ],
    },
}


def assert_optimization_indexes(engine, present=True):
    inspector = inspect(engine)

    for table_name, expected_indexes in EXPECTED_OPTIMIZATION_INDEXES.items():
        actual_indexes = {
            index["name"]: index
            for index in inspector.get_indexes(
                table_name,
                schema="public",
            )
        }

        for index_name, columns in expected_indexes.items():
            if present:
                assert index_name in actual_indexes

                index = actual_indexes[index_name]

                assert index["column_names"] == columns
                assert index["unique"] is False

            else:
                assert index_name not in actual_indexes


@pytest.fixture
def priority_schema(
    migration_config,
    clean_migration_db,
):
    command.upgrade(
        migration_config,
        PRIORITY_REVISION,
    )

    assert get_current_revision(clean_migration_db) == PRIORITY_REVISION

    return clean_migration_db


# ==========================================
# Test 17: Upgrade creates optimization indexes
# ==========================================


def test_index_migration_upgrade(
    migration_config,
    priority_schema,
):
    # Verify the indexes do not exist before upgrading.
    assert_optimization_indexes(
        priority_schema,
        present=False,
    )

    command.upgrade(
        migration_config,
        INDEX_REVISION,
    )

    assert_optimization_indexes(
        priority_schema,
        present=True,
    )

    assert get_current_revision(priority_schema) == INDEX_REVISION

    assert "priority" in get_application_columns(priority_schema)

    assert get_database_enums(priority_schema) == EXPECTED_ENUMS


# ==========================================
# Test 18: Downgrade removes optimization indexes
# ==========================================


def test_index_migration_downgrade(
    migration_config,
    latest_schema,
):
    assert_optimization_indexes(
        latest_schema,
        present=True,
    )

    command.downgrade(
        migration_config,
        PRIORITY_REVISION,
    )

    assert_optimization_indexes(
        latest_schema,
        present=False,
    )

    assert get_current_revision(latest_schema) == PRIORITY_REVISION

    inspector = inspect(latest_schema)

    tables = set(inspector.get_table_names())

    assert tables == EXPECTED_TABLES | {"alembic_version"}

    assert "priority" in get_application_columns(latest_schema)

    # Existing unique constraints must survive.
    interview_constraints = {
        constraint["name"]
        for constraint in inspector.get_unique_constraints(
            "interviews",
            schema="public",
        )
    }

    assert "uq_interviews_application_round" in interview_constraints

    company_constraints = {
        constraint["name"]
        for constraint in inspector.get_unique_constraints(
            "companies",
            schema="public",
        )
    }

    assert "uq_companies_name" in company_constraints

    assert get_database_enums(latest_schema) == EXPECTED_ENUMS


# ==========================================
# Test 19: Index migration can be reapplied
# ==========================================


def test_index_migration_can_be_reapplied(
    migration_config,
    latest_schema,
):
    command.downgrade(
        migration_config,
        PRIORITY_REVISION,
    )

    assert_optimization_indexes(
        latest_schema,
        present=False,
    )

    command.upgrade(
        migration_config,
        INDEX_REVISION,
    )

    assert_optimization_indexes(
        latest_schema,
        present=True,
    )

    assert get_current_revision(latest_schema) == INDEX_REVISION

    # Verify database schema and ORM metadata agree.
    command.check(migration_config)


# ==========================================
# Test 20: Index migration preserves existing data
# ==========================================


def test_index_migration_preserves_data(
    migration_config,
    priority_schema,
):
    application_id = insert_application(priority_schema)

    # Create additional dependent records.
    with priority_schema.begin() as connection:

        connection.execute(
            text("""
                INSERT INTO application_status_history (
                    application_id,
                    old_status,
                    new_status
                )
                VALUES (
                    :application_id,
                    NULL,
                    'APPLIED'
                )
            """),
            {"application_id": application_id},
        )

        connection.execute(
            text("""
                INSERT INTO interviews (
                    application_id,
                    round_number,
                    interview_type,
                    scheduled_at,
                    duration_minutes
                )
                VALUES (
                    :application_id,
                    1,
                    'TECHNICAL',
                    CURRENT_TIMESTAMP + INTERVAL '1 day',
                    60
                )
            """),
            {"application_id": application_id},
        )

    def snapshot(engine):
        data = {}

        # EXPECTED_TABLES contains only the five
        # known application table names.
        with engine.connect() as connection:
            for table_name in sorted(EXPECTED_TABLES):
                rows = (
                    connection.execute(
                        text(f"SELECT * FROM {table_name} " "ORDER BY id")
                    )
                    .mappings()
                    .all()
                )

                data[table_name] = [dict(row) for row in rows]

        return data

    before = snapshot(priority_schema)

    # Confirm the snapshot contains meaningful data.
    assert all(len(rows) == 1 for rows in before.values())

    # Upgrade.
    command.upgrade(
        migration_config,
        INDEX_REVISION,
    )

    assert_optimization_indexes(
        priority_schema,
        present=True,
    )

    assert snapshot(priority_schema) == before

    # Downgrade.
    command.downgrade(
        migration_config,
        PRIORITY_REVISION,
    )

    assert_optimization_indexes(
        priority_schema,
        present=False,
    )

    assert snapshot(priority_schema) == before

    # Re-upgrade.
    command.upgrade(
        migration_config,
        INDEX_REVISION,
    )

    assert_optimization_indexes(
        priority_schema,
        present=True,
    )

    assert snapshot(priority_schema) == before

    assert get_current_revision(priority_schema) == INDEX_REVISION
