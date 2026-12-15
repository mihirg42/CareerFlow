from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from fastapi.testclient import TestClient
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError, PendingRollbackError

from app.main import app

from app.models import (
    Application,
    ApplicationStatusHistory,
    Company,
    Interview,
    User,
)

from app.repositories.postgres_application_repository import (
    PostgresApplicationRepository,
)

from app.schemas.application import ApplicationStatus

IST = ZoneInfo("Asia/Kolkata")


class InjectedFailure(RuntimeError):
    pass


@pytest.fixture
def transaction_client(
    monkeypatch,
    pg_db,
    pg_user,
    pg_session_factory,
):
    user_id = pg_user.id

    # Initial test records must be committed so that
    # subsequent HTTP requests can see them.
    pg_db.commit()

    monkeypatch.setenv("DB_USER", "test")
    monkeypatch.setenv("DB_PASSWORD", "test")
    monkeypatch.setenv("DB_NAME", "careerflow_test")
    monkeypatch.setenv("DEV_USER_ID", str(user_id))

    from app.db import session

    monkeypatch.setattr(
        session,
        "SessionLocal",
        pg_session_factory,
    )

    with TestClient(
        app,
        raise_server_exceptions=True,
    ) as client:
        yield client


@pytest.fixture
def schedule_payload():
    return {
        "round_number": 1,
        "interview_type": "TECHNICAL",
        "scheduled_at": (datetime.now(IST) + timedelta(days=1)).isoformat(),
        "duration_minutes": 60,
    }


def count_rows(db, model, *conditions):
    stmt = select(func.count()).select_from(model)

    if conditions:
        stmt = stmt.where(*conditions)

    return db.scalar(stmt)


def get_company(db, name):
    stmt = select(Company).where(Company.name == name)

    return db.scalars(stmt).one_or_none()


def history_count(db, app_id):
    return count_rows(
        db,
        ApplicationStatusHistory,
        ApplicationStatusHistory.application_id == app_id,
    )


def interview_count(db, app_id):
    return count_rows(
        db,
        Interview,
        Interview.application_id == app_id,
    )


def create_application(client, payload):
    response = client.post(
        "/applications",
        json=payload.model_dump(mode="json"),
    )

    assert response.status_code == 201, response.text

    return response.json()["id"]


def change_application_status(client, app_id, new_status):
    response = client.patch(
        f"/applications/{app_id}/status",
        json={"status": new_status},
    )

    assert response.status_code == 200, response.text

    return response.json()


def schedule_interview(client, app_id, payload):
    return client.post(
        f"/applications/{app_id}/schedule-interview",
        json=payload,
    )


def create_shortlisted_application(client, payload):
    app_id = create_application(client, payload)

    change_application_status(
        client,
        app_id,
        "SHORTLISTED",
    )

    return app_id


def test_successful_transaction_persists(
    pg_db,
    pg_session_factory,
):
    with pg_session_factory() as db:
        company = Company(name="Transaction Company")
        db.add(company)
        db.commit()

        company_id = company.id

    with pg_session_factory() as db:
        persisted = db.get(Company, company_id)

        assert persisted is not None
        assert persisted.name == "Transaction Company"


def test_explicit_rollback_removes_uncommitted_record(
    pg_db,
    pg_session_factory,
):
    with pg_session_factory() as db:
        company = Company(name="Rollback Company")

        db.add(company)
        db.flush()

        company_id = company.id

        assert db.get(Company, company_id) is not None

        db.rollback()

    with pg_session_factory() as db:
        assert db.get(Company, company_id) is None


def test_flush_not_visible_to_another_session(
    pg_db,
    pg_session_factory,
):
    with (
        pg_session_factory() as db1,
        pg_session_factory() as db2,
    ):
        company = Company(name="Uncommitted Company")

        db1.add(company)
        db1.flush()

        company_id = company.id

        assert db1.get(Company, company_id) is not None
        assert db2.get(Company, company_id) is None

        db1.rollback()


def test_commit_makes_record_visible(
    pg_db,
    pg_session_factory,
):
    with (
        pg_session_factory() as db1,
        pg_session_factory() as db2,
    ):
        company = Company(name="Visible Company")

        db1.add(company)
        db1.flush()

        company_id = company.id

        assert db2.get(Company, company_id) is None

        db1.commit()

        assert db2.get(Company, company_id) is not None


def test_transaction_context_commits_on_success(
    pg_db,
    pg_session_factory,
):
    with pg_session_factory.begin() as db:
        company = Company(name="Context Success")

        db.add(company)
        db.flush()

        company_id = company.id

    with pg_session_factory() as db:
        assert db.get(Company, company_id) is not None


def test_transaction_context_rolls_back_on_exception(
    pg_db,
    pg_session_factory,
):
    with pytest.raises(InjectedFailure):

        with pg_session_factory.begin() as db:
            company = Company(name="Context Failure")

            db.add(company)
            db.flush()

            company_id = company.id

            assert db.get(Company, company_id) is not None

            raise InjectedFailure("Intentional failure")

    with pg_session_factory() as db:
        assert db.get(Company, company_id) is None


def test_integrity_failure_requires_rollback(
    pg_db,
    pg_session_factory,
):
    with pg_session_factory() as db:

        db.add(Company(name="Duplicate Company"))
        db.flush()

        db.add(Company(name="Duplicate Company"))

        with pytest.raises(IntegrityError) as exc_info:
            db.flush()

        assert exc_info.value.orig.sqlstate == "23505"

        assert exc_info.value.orig.diag.constraint_name == "uq_companies_name"

        assert db.is_active is False
        assert db.in_transaction() is True

        with pytest.raises(PendingRollbackError):
            db.scalars(select(Company)).all()

        db.rollback()


def test_session_can_be_reused_after_rollback(
    pg_db,
    pg_session_factory,
):
    with pg_session_factory() as db:

        db.add(Company(name="Duplicate Company"))
        db.flush()

        db.add(Company(name="Duplicate Company"))

        with pytest.raises(IntegrityError):
            db.flush()

        db.rollback()

        assert db.is_active is True
        assert db.in_transaction() is False

        assert get_company(db, "Duplicate Company") is None

        db.add(Company(name="Recovered Company"))
        db.commit()

    with pg_session_factory() as db:
        assert get_company(db, "Recovered Company") is not None


def test_savepoint_rollback_preserves_outer_writes(
    pg_db,
    pg_session_factory,
):
    with pg_session_factory.begin() as db:

        db.add(Company(name="Company A"))
        db.flush()

        with pytest.raises(IntegrityError) as exc_info:

            with db.begin_nested():

                db.add(Company(name="Company B"))
                db.flush()

                assert get_company(db, "Company B") is not None

                db.add(Company(name="Company A"))
                db.flush()

        assert exc_info.value.orig.sqlstate == "23505"

        assert db.is_active is True

        assert get_company(db, "Company A") is not None
        assert get_company(db, "Company B") is None

        db.add(Company(name="Company C"))

    with pg_session_factory() as db:
        assert get_company(db, "Company A") is not None
        assert get_company(db, "Company B") is None
        assert get_company(db, "Company C") is not None


def test_outer_rollback_removes_successful_nested_writes(
    pg_db,
    pg_session_factory,
):
    with pg_session_factory() as db:

        db.add(Company(name="Outer Company"))
        db.flush()

        with db.begin_nested():
            db.add(Company(name="Nested Company"))
            db.flush()

        # Nested transaction succeeded.
        assert get_company(db, "Nested Company") is not None

        # But the outer transaction is still uncommitted.
        db.rollback()

    with pg_session_factory() as db:
        assert get_company(db, "Outer Company") is None
        assert get_company(db, "Nested Company") is None


def test_application_creation_rolls_back_when_history_fails(
    transaction_client,
    pg_session_factory,
    pg_application_payload,
    monkeypatch,
):
    def fail_history(self, app_id, old_status, new_status):

        # Prove that the application INSERT already happened.
        assert (
            count_rows(
                self.db,
                Application,
                Application.id == app_id,
            )
            == 1
        )

        assert (
            get_company(
                self.db,
                pg_application_payload.company_name,
            )
            is not None
        )

        raise InjectedFailure("History insertion failed")

    monkeypatch.setattr(
        PostgresApplicationRepository,
        "_record_status_change",
        fail_history,
    )

    with pytest.raises(
        InjectedFailure,
        match="History insertion failed",
    ):
        transaction_client.post(
            "/applications",
            json=pg_application_payload.model_dump(mode="json"),
        )

    with pg_session_factory() as db:
        assert count_rows(db, Application) == 0

        assert (
            count_rows(
                db,
                ApplicationStatusHistory,
            )
            == 0
        )

        assert (
            get_company(
                db,
                pg_application_payload.company_name,
            )
            is None
        )


# Test 12 — Company rollback when application creation fails
def test_company_rolls_back_when_application_creation_fails(
    transaction_client,
    pg_session_factory,
    pg_application_payload,
    monkeypatch,
):
    original_prepare_data = PostgresApplicationRepository._prepare_data

    def fail_after_company_creation(self, application_data):
        original_prepare_data(self, application_data)

        assert (
            get_company(
                self.db,
                application_data.company_name,
            )
            is not None
        )

        assert count_rows(self.db, Application) == 0

        raise InjectedFailure("Application creation failed")

    monkeypatch.setattr(
        PostgresApplicationRepository,
        "_prepare_data",
        fail_after_company_creation,
    )

    with pytest.raises(
        InjectedFailure,
        match="Application creation failed",
    ):
        transaction_client.post(
            "/applications",
            json=pg_application_payload.model_dump(mode="json"),
        )

    with pg_session_factory() as db:
        assert (
            get_company(
                db,
                pg_application_payload.company_name,
            )
            is None
        )

        assert count_rows(db, Application) == 0


# Test 13 — Status update rollback when history insertion fails
def test_status_update_rolls_back_when_history_fails(
    transaction_client,
    pg_session_factory,
    pg_application_payload,
    monkeypatch,
):
    app_id = create_application(
        transaction_client,
        pg_application_payload,
    )

    with pg_session_factory() as db:
        original_history_count = history_count(db, app_id)

        original_updated_at = db.get(
            Application,
            app_id,
        ).updated_at

    original_record_history = PostgresApplicationRepository._record_status_change

    def fail_after_history_insert(
        self,
        app_id,
        old_status,
        new_status,
    ):
        original_record_history(
            self,
            app_id,
            old_status,
            new_status,
        )

        # Verify that the status UPDATE and history INSERT
        # occurred before injecting the failure.
        application = self.db.get(Application, app_id)

        assert application.status == ApplicationStatus.SHORTLISTED

        assert history_count(self.db, app_id) == original_history_count + 1

        raise InjectedFailure("Failure after history insert")

    monkeypatch.setattr(
        PostgresApplicationRepository,
        "_record_status_change",
        fail_after_history_insert,
    )

    with pytest.raises(
        InjectedFailure,
        match="Failure after history insert",
    ):
        transaction_client.patch(
            f"/applications/{app_id}/status",
            json={"status": "SHORTLISTED"},
        )

    with pg_session_factory() as db:
        application = db.get(Application, app_id)

        assert application.status == ApplicationStatus.APPLIED
        assert application.updated_at == original_updated_at

        assert history_count(db, app_id) == original_history_count


# Test 14 — Failed application deletion preserves dependents
def test_failed_application_deletion_preserves_dependents(
    transaction_client,
    pg_session_factory,
    pg_application_payload,
    schedule_payload,
    monkeypatch,
):
    app_id = create_shortlisted_application(
        transaction_client,
        pg_application_payload,
    )

    response = transaction_client.post(
        "/interviews",
        json={
            **schedule_payload,
            "application_id": app_id,
        },
    )

    assert response.status_code == 201

    interview_id = response.json()["id"]

    with pg_session_factory() as db:
        original_history_count = history_count(db, app_id)

    original_delete = PostgresApplicationRepository.delete

    def fail_after_delete(self, app_id):
        original_delete(self, app_id)

        # Verify that deletion occurred inside the transaction.
        assert (
            count_rows(
                self.db,
                Application,
                Application.id == app_id,
            )
            == 0
        )

        assert interview_count(self.db, app_id) == 0
        assert history_count(self.db, app_id) == 0

        raise InjectedFailure("Failure after application deletion")

    monkeypatch.setattr(
        PostgresApplicationRepository,
        "delete",
        fail_after_delete,
    )

    with pytest.raises(
        InjectedFailure,
        match="Failure after application deletion",
    ):
        transaction_client.delete(f"/applications/{app_id}")

    with pg_session_factory() as db:
        assert db.get(Application, app_id) is not None
        assert db.get(Interview, interview_id) is not None

        assert history_count(db, app_id) == original_history_count


# Test 15 — Successful atomic interview scheduling
def test_schedule_interview_transitions_shortlisted_application(
    transaction_client,
    pg_session_factory,
    pg_application_payload,
    schedule_payload,
):
    app_id = create_shortlisted_application(
        transaction_client,
        pg_application_payload,
    )

    with pg_session_factory() as db:
        original_history_count = history_count(db, app_id)

    response = schedule_interview(
        transaction_client,
        app_id,
        schedule_payload,
    )

    assert response.status_code == 201, response.text

    result = response.json()

    assert result["application"]["id"] == app_id
    assert result["application"]["status"] == "INTERVIEW"

    assert result["interview"]["application_id"] == app_id
    assert result["interview"]["status"] == "SCHEDULED"
    assert result["interview"]["round_number"] == 1

    interview_id = result["interview"]["id"]

    with pg_session_factory() as db:
        application = db.get(Application, app_id)
        interview = db.get(Interview, interview_id)

        assert application.status == ApplicationStatus.INTERVIEW
        assert interview is not None
        assert interview.application_id == app_id

        assert history_count(db, app_id) == original_history_count + 1

        history = db.scalars(
            select(ApplicationStatusHistory)
            .where(ApplicationStatusHistory.application_id == app_id)
            .order_by(ApplicationStatusHistory.id.desc())
            .limit(1)
        ).one()

        assert history.old_status == ApplicationStatus.SHORTLISTED
        assert history.new_status == ApplicationStatus.INTERVIEW


# Test 16 — No redundant history when already in INTERVIEW
def test_schedule_interview_does_not_duplicate_history(
    transaction_client,
    pg_session_factory,
    pg_application_payload,
    schedule_payload,
):
    app_id = create_shortlisted_application(
        transaction_client,
        pg_application_payload,
    )

    change_application_status(
        transaction_client,
        app_id,
        "INTERVIEW",
    )

    with pg_session_factory() as db:
        original_history_count = history_count(db, app_id)

    response = schedule_interview(
        transaction_client,
        app_id,
        schedule_payload,
    )

    assert response.status_code == 201

    assert response.json()["application"]["status"] == "INTERVIEW"

    with pg_session_factory() as db:
        assert interview_count(db, app_id) == 1

        assert history_count(db, app_id) == original_history_count

        assert db.get(Application, app_id).status == ApplicationStatus.INTERVIEW


# Test 17 — Reject all ineligible application statuses
@pytest.mark.parametrize(
    "application_status",
    [
        ApplicationStatus.APPLIED,
        ApplicationStatus.OFFERED,
        ApplicationStatus.REJECTED,
        ApplicationStatus.WITHDRAWN,
    ],
)
def test_schedule_interview_rejects_invalid_application_status(
    transaction_client,
    pg_session_factory,
    pg_application_payload,
    schedule_payload,
    application_status,
):
    app_id = create_application(
        transaction_client,
        pg_application_payload,
    )

    if application_status == ApplicationStatus.OFFERED:
        change_application_status(
            transaction_client,
            app_id,
            "SHORTLISTED",
        )

        change_application_status(
            transaction_client,
            app_id,
            "INTERVIEW",
        )

        change_application_status(
            transaction_client,
            app_id,
            "OFFERED",
        )

    elif application_status != ApplicationStatus.APPLIED:
        change_application_status(
            transaction_client,
            app_id,
            application_status.value,
        )

    with pg_session_factory() as db:
        original_history_count = history_count(db, app_id)

    response = schedule_interview(
        transaction_client,
        app_id,
        schedule_payload,
    )

    assert response.status_code == 409

    with pg_session_factory() as db:
        assert db.get(Application, app_id).status == application_status

        assert interview_count(db, app_id) == 0

        assert history_count(db, app_id) == original_history_count


# Test 18 — Duplicate round must not change application status
def test_duplicate_interview_round_does_not_change_status(
    transaction_client,
    pg_session_factory,
    pg_application_payload,
    schedule_payload,
):
    app_id = create_shortlisted_application(
        transaction_client,
        pg_application_payload,
    )

    # Create an interview through the original endpoint.
    response = transaction_client.post(
        "/interviews",
        json={
            **schedule_payload,
            "application_id": app_id,
        },
    )

    assert response.status_code == 201

    with pg_session_factory() as db:
        original_history_count = history_count(db, app_id)

        assert db.get(Application, app_id).status == ApplicationStatus.SHORTLISTED

    response = schedule_interview(
        transaction_client,
        app_id,
        schedule_payload,
    )

    assert response.status_code == 409

    with pg_session_factory() as db:
        assert db.get(Application, app_id).status == ApplicationStatus.SHORTLISTED

        assert interview_count(db, app_id) == 1

        assert history_count(db, app_id) == original_history_count


# Test 19 — Rollback of the entire atomic scheduling workflow
def test_schedule_interview_rolls_back_entire_workflow(
    transaction_client,
    pg_session_factory,
    pg_application_payload,
    schedule_payload,
    monkeypatch,
):
    app_id = create_shortlisted_application(
        transaction_client,
        pg_application_payload,
    )

    with pg_session_factory() as db:
        original_history_count = history_count(db, app_id)

        original_updated_at = db.get(
            Application,
            app_id,
        ).updated_at

    original_record_history = PostgresApplicationRepository._record_status_change

    def fail_after_history_insert(
        self,
        app_id,
        old_status,
        new_status,
    ):
        original_record_history(
            self,
            app_id,
            old_status,
            new_status,
        )

        # Verify that both repositories' writes are visible
        # inside the shared transaction.
        assert interview_count(self.db, app_id) == 1

        assert self.db.get(Application, app_id).status == ApplicationStatus.INTERVIEW

        assert history_count(self.db, app_id) == original_history_count + 1

        raise InjectedFailure("Atomic scheduling workflow failed")

    monkeypatch.setattr(
        PostgresApplicationRepository,
        "_record_status_change",
        fail_after_history_insert,
    )

    with pytest.raises(
        InjectedFailure,
        match="Atomic scheduling workflow failed",
    ):
        schedule_interview(
            transaction_client,
            app_id,
            schedule_payload,
        )

    # Verify rollback using a fresh Session.
    with pg_session_factory() as db:
        application = db.get(Application, app_id)

        assert application.status == ApplicationStatus.SHORTLISTED
        assert application.updated_at == original_updated_at

        assert interview_count(db, app_id) == 0

        assert history_count(db, app_id) == original_history_count


# Test 20 — Another user's application cannot be modified
def test_schedule_interview_rejects_another_users_application(
    transaction_client,
    pg_session_factory,
    pg_application_payload,
    schedule_payload,
):
    with pg_session_factory.begin() as db:
        other_user = User(
            email="other@example.com",
            password_hash="test-only",
            full_name="Other User",
        )

        db.add(other_user)
        db.flush()

        other_repo = PostgresApplicationRepository(
            db=db,
            user_id=other_user.id,
        )

        application = other_repo.create(pg_application_payload)

        app_id = application["id"]

        other_repo.update_status(
            app_id,
            ApplicationStatus.SHORTLISTED,
        )

        original_history_count = history_count(db, app_id)

    response = schedule_interview(
        transaction_client,
        app_id,
        schedule_payload,
    )

    assert response.status_code == 404

    with pg_session_factory() as db:
        application = db.get(Application, app_id)

        assert application is not None

        assert application.status == ApplicationStatus.SHORTLISTED

        assert interview_count(db, app_id) == 0

        assert history_count(db, app_id) == original_history_count


# Test 21 — Missing application returns HTTP 404
def test_schedule_interview_returns_404_for_missing_application(
    transaction_client,
    pg_session_factory,
    schedule_payload,
):
    response = schedule_interview(
        transaction_client,
        999999,
        schedule_payload,
    )

    assert response.status_code == 404

    with pg_session_factory() as db:
        assert count_rows(db, Interview) == 0


# Test 22 — Reject interview schedules in the past
def test_schedule_interview_rejects_past_schedule(
    transaction_client,
    pg_session_factory,
    pg_application_payload,
    schedule_payload,
):
    app_id = create_shortlisted_application(
        transaction_client,
        pg_application_payload,
    )

    schedule_payload["scheduled_at"] = (
        datetime.now(IST) - timedelta(days=1)
    ).isoformat()

    with pg_session_factory() as db:
        original_history_count = history_count(db, app_id)

    response = schedule_interview(
        transaction_client,
        app_id,
        schedule_payload,
    )

    assert response.status_code == 422

    with pg_session_factory() as db:
        assert interview_count(db, app_id) == 0

        assert db.get(Application, app_id).status == ApplicationStatus.SHORTLISTED

        assert history_count(db, app_id) == original_history_count


# Test 23 — Reject invalid request fields
@pytest.mark.parametrize(
    "field,value",
    [
        ("round_number", 0),
        ("duration_minutes", 0),
        ("interview_type", "INVALID"),
    ],
)
def test_schedule_interview_rejects_invalid_request(
    transaction_client,
    pg_session_factory,
    pg_application_payload,
    schedule_payload,
    field,
    value,
):
    app_id = create_shortlisted_application(
        transaction_client,
        pg_application_payload,
    )

    schedule_payload[field] = value

    response = schedule_interview(
        transaction_client,
        app_id,
        schedule_payload,
    )

    assert response.status_code == 422

    with pg_session_factory() as db:
        assert interview_count(db, app_id) == 0

        assert db.get(Application, app_id).status == ApplicationStatus.SHORTLISTED


# Test 24 — Preserve original interview endpoint behavior
def test_original_interview_endpoint_preserves_status(
    transaction_client,
    pg_session_factory,
    pg_application_payload,
    schedule_payload,
):
    app_id = create_shortlisted_application(
        transaction_client,
        pg_application_payload,
    )

    with pg_session_factory() as db:
        original_history_count = history_count(db, app_id)

    response = transaction_client.post(
        "/interviews",
        json={
            **schedule_payload,
            "application_id": app_id,
        },
    )

    assert response.status_code == 201

    with pg_session_factory() as db:
        assert interview_count(db, app_id) == 1

        assert db.get(Application, app_id).status == ApplicationStatus.SHORTLISTED

        assert history_count(db, app_id) == original_history_count
