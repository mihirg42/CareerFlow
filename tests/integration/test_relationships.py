from contextlib import contextmanager

import pytest

from sqlalchemy import event, select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import (
    lazyload,
    joinedload,
    selectinload,
)

from app.models import (
    User,
    Company,
    Application,
    Interview,
    ApplicationStatusHistory,
)

from app.schemas.application import ApplicationStatus


@contextmanager
def count_selects(db):
    statements = []
    connection = db.connection()

    def before_cursor_execute(
        conn,
        cursor,
        statement,
        parameters,
        context,
        executemany,
    ):
        if statement.lstrip().upper().startswith("SELECT"):
            statements.append(statement)

    event.listen(
        connection,
        "before_cursor_execute",
        before_cursor_execute,
    )

    try:
        yield statements
    finally:
        event.remove(
            connection,
            "before_cursor_execute",
            before_cursor_execute,
        )


def count_related(db, model, application_id):
    return db.scalar(
        select(func.count())
        .select_from(model)
        .where(model.application_id == application_id)
    )


@pytest.fixture
def application_model(pg_db, pg_application):
    app_id = pg_application["id"]

    pg_db.flush()
    pg_db.expunge_all()

    application = pg_db.get(Application, app_id)

    assert application is not None

    return application


@pytest.fixture
def interview_model(pg_db, pg_interview):
    interview_id = pg_interview["id"]

    pg_db.flush()
    pg_db.expunge_all()

    interview = pg_db.get(Interview, interview_id)

    assert interview is not None

    return interview


# --------------------------------------------------
# 1. Application -> User
# --------------------------------------------------


def test_application_user(application_model):
    user = application_model.user

    assert isinstance(user, User)
    assert user.id == application_model.user_id
    assert user.email == "test@example.com"


# --------------------------------------------------
# 2. Application -> Company
# --------------------------------------------------


def test_application_company(application_model):
    company = application_model.company

    assert isinstance(company, Company)
    assert company.id == application_model.company_id
    assert company.name == "Microsoft"


# --------------------------------------------------
# 3. User -> Applications
# --------------------------------------------------


def test_user_applications(application_model):
    user = application_model.user

    application_ids = {app.id for app in user.applications}

    assert application_ids == {application_model.id}

    assert all(app.user_id == user.id for app in user.applications)


# --------------------------------------------------
# 4. Company -> Applications
# --------------------------------------------------


def test_company_applications(application_model):
    company = application_model.company

    application_ids = {app.id for app in company.applications}

    assert application_ids == {application_model.id}

    assert all(app.company_id == company.id for app in company.applications)


# --------------------------------------------------
# 5. Application -> Interviews
# --------------------------------------------------


def test_application_interviews(
    pg_db,
    interview_model,
):
    application = pg_db.get(
        Application,
        interview_model.application_id,
    )

    assert application is not None
    assert len(application.interviews) == 1

    assert application.interviews[0].id == interview_model.id
    assert application.interviews[0].round_number == 1


# --------------------------------------------------
# 6. Interview -> Application
# --------------------------------------------------


def test_interview_application(interview_model):
    application = interview_model.application

    assert isinstance(application, Application)

    assert application.id == interview_model.application_id


# --------------------------------------------------
# 7. Application -> Status history
# --------------------------------------------------


def test_application_status_history(
    pg_db,
    pg_app_repo,
    pg_application,
):
    app_id = pg_application["id"]

    pg_app_repo.update_status(
        app_id,
        ApplicationStatus.SHORTLISTED,
    )

    pg_db.flush()
    pg_db.expunge_all()

    application = pg_db.get(Application, app_id)

    history = sorted(
        application.status_history,
        key=lambda record: record.id,
    )

    assert len(history) == 2

    assert history[0].old_status is None
    assert history[0].new_status == ApplicationStatus.APPLIED

    assert history[1].old_status == ApplicationStatus.APPLIED
    assert history[1].new_status == ApplicationStatus.SHORTLISTED


# --------------------------------------------------
# 8. Status history -> Application
# --------------------------------------------------


def test_history_application(
    pg_db,
    pg_application,
):
    app_id = pg_application["id"]

    pg_db.expunge_all()

    history = pg_db.scalars(
        select(ApplicationStatusHistory).where(
            ApplicationStatusHistory.application_id == app_id
        )
    ).one()

    assert isinstance(history.application, Application)

    assert history.application.id == app_id


# --------------------------------------------------
# 9. Empty relationship collection
# --------------------------------------------------


def test_application_without_interviews(
    application_model,
):
    assert application_model.interviews == []


# --------------------------------------------------
# 10. Bidirectional relationship synchronization
# --------------------------------------------------


def test_bidirectional_relationships(
    pg_db,
    interview_model,
):
    application = interview_model.application

    user = application.user
    company = application.company

    # Both directions refer to the same ORM instances.
    assert any(app is application for app in user.applications)

    assert any(app is application for app in company.applications)

    assert any(interview is interview_model for interview in application.interviews)

    for history in application.status_history:
        assert history.application is application

    # Test synchronization when changing a relationship.
    new_company = Company(name="New Company")

    pg_db.add(new_company)
    pg_db.flush()

    # Load the new company's collection before assignment.
    assert new_company.applications == []

    application.company = new_company

    assert application not in company.applications
    assert application in new_company.applications

    pg_db.flush()

    assert application.company_id == new_company.id

    stored_company_id = pg_db.scalar(
        select(Application.company_id).where(Application.id == application.id)
    )

    assert stored_company_id == new_company.id


# --------------------------------------------------
# 11. Delete application -> Delete interviews
# --------------------------------------------------


@pytest.mark.parametrize("load_children", [False, True])
def test_application_delete_cascades_interviews(
    pg_db,
    pg_app_repo,
    pg_int_repo,
    pg_application,
    pg_interview,
    pg_application_payload,
    pg_interview_payload,
    load_children,
):
    app_id = pg_application["id"]

    # Create an unrelated application and interview.
    other = pg_app_repo.create(pg_application_payload)

    other_interview = pg_int_repo.create(
        pg_interview_payload.model_copy(update={"application_id": other["id"]})
    )

    pg_db.flush()
    pg_db.expunge_all()

    application = pg_db.get(Application, app_id)

    assert count_related(pg_db, Interview, app_id) == 1

    if load_children:
        assert len(application.interviews) == 1

    pg_db.delete(application)
    pg_db.flush()

    assert count_related(pg_db, Interview, app_id) == 0

    assert (
        pg_db.scalar(
            select(func.count())
            .select_from(Application)
            .where(Application.id == app_id)
        )
        == 0
    )

    # Unrelated records must survive.
    assert (
        count_related(
            pg_db,
            Interview,
            other["id"],
        )
        == 1
    )

    assert (
        pg_db.get(
            Interview,
            other_interview["id"],
        )
        is not None
    )


# --------------------------------------------------
# 12. Delete application -> Delete status history
# --------------------------------------------------


@pytest.mark.parametrize("load_children", [False, True])
def test_application_delete_cascades_history(
    pg_db,
    pg_app_repo,
    pg_application,
    pg_application_payload,
    load_children,
):
    app_id = pg_application["id"]

    pg_app_repo.update_status(
        app_id,
        ApplicationStatus.SHORTLISTED,
    )

    other = pg_app_repo.create(pg_application_payload)

    pg_db.flush()
    pg_db.expunge_all()

    application = pg_db.get(Application, app_id)

    assert (
        count_related(
            pg_db,
            ApplicationStatusHistory,
            app_id,
        )
        == 2
    )

    if load_children:
        assert len(application.status_history) == 2

    pg_db.delete(application)
    pg_db.flush()

    assert (
        count_related(
            pg_db,
            ApplicationStatusHistory,
            app_id,
        )
        == 0
    )

    assert (
        pg_db.scalar(
            select(func.count())
            .select_from(Application)
            .where(Application.id == app_id)
        )
        == 0
    )

    # Other applications' history must remain.
    assert (
        count_related(
            pg_db,
            ApplicationStatusHistory,
            other["id"],
        )
        == 1
    )


# --------------------------------------------------
# 13. Referenced user deletion is restricted
# --------------------------------------------------


@pytest.mark.parametrize("load_children", [False, True])
def test_user_delete_restricted(
    pg_db,
    application_model,
    load_children,
):
    app_id = application_model.id
    user_id = application_model.user_id

    user = pg_db.get(User, user_id)

    if load_children:
        assert len(user.applications) == 1

    with pytest.raises(IntegrityError) as exc_info:
        with pg_db.begin_nested():
            pg_db.delete(user)
            pg_db.flush()

    assert exc_info.value.orig.sqlstate == "23503"

    assert exc_info.value.orig.diag.constraint_name == "fk_applications_user"

    pg_db.expire_all()

    assert pg_db.get(User, user_id) is not None

    application = pg_db.get(Application, app_id)

    assert application is not None
    assert application.user_id == user_id


# --------------------------------------------------
# 14. Referenced company deletion is restricted
# --------------------------------------------------


@pytest.mark.parametrize("load_children", [False, True])
def test_company_delete_restricted(
    pg_db,
    application_model,
    load_children,
):
    app_id = application_model.id
    company_id = application_model.company_id

    company = pg_db.get(Company, company_id)

    if load_children:
        assert len(company.applications) == 1

    with pytest.raises(IntegrityError) as exc_info:
        with pg_db.begin_nested():
            pg_db.delete(company)
            pg_db.flush()

    assert exc_info.value.orig.sqlstate == "23503"

    assert exc_info.value.orig.diag.constraint_name == "fk_applications_company"

    pg_db.expire_all()

    assert pg_db.get(Company, company_id) is not None

    application = pg_db.get(Application, app_id)

    assert application is not None
    assert application.company_id == company_id


# --------------------------------------------------
# 15. Joined company loading prevents N+1
# --------------------------------------------------


def test_joinedload_company_query_count(
    pg_db,
    pg_app_repo,
    pg_application_payload,
):
    company_names = [
        "Microsoft",
        "Google",
        "Amazon",
    ]

    for name in company_names:
        payload = pg_application_payload.model_copy(update={"company_name": name})

        pg_app_repo.create(payload)

    pg_db.flush()
    pg_db.expunge_all()

    # Establish the lazy-loading baseline.
    with count_selects(pg_db) as lazy_queries:
        applications = pg_db.scalars(
            select(Application).options(lazyload(Application.company))
        ).all()

        lazy_names = {app.company.name for app in applications}

    assert len(applications) == 3
    assert lazy_names == set(company_names)
    assert len(lazy_queries) == 4

    # Clear the identity map before the next measurement.
    pg_db.expunge_all()

    with count_selects(pg_db) as joined_queries:
        applications = pg_db.scalars(
            select(Application).options(joinedload(Application.company))
        ).all()

        joined_names = {app.company.name for app in applications}

    assert len(applications) == 3
    assert joined_names == lazy_names

    assert len(joined_queries) == 1


# --------------------------------------------------
# 16. Select-in interview loading prevents N+1
# --------------------------------------------------


def test_selectinload_interview_query_count(
    pg_db,
    pg_app_repo,
    pg_int_repo,
    pg_application,
    pg_application_payload,
    pg_interview_payload,
):
    first_id = pg_application["id"]

    second = pg_app_repo.create(pg_application_payload)

    third = pg_app_repo.create(pg_application_payload)

    # First application has two interviews.
    for round_number in [1, 2]:
        pg_int_repo.create(
            pg_interview_payload.model_copy(
                update={
                    "application_id": first_id,
                    "round_number": round_number,
                }
            )
        )

    # Second application has one interview.
    pg_int_repo.create(
        pg_interview_payload.model_copy(
            update={
                "application_id": second["id"],
                "round_number": 1,
            }
        )
    )

    # Third application intentionally has none.
    expected = {
        first_id: 2,
        second["id"]: 1,
        third["id"]: 0,
    }

    pg_db.flush()
    pg_db.expunge_all()

    # Lazy-loading baseline.
    with count_selects(pg_db) as lazy_queries:
        applications = pg_db.scalars(
            select(Application).options(lazyload(Application.interviews))
        ).all()

        lazy_counts = {app.id: len(app.interviews) for app in applications}

    assert lazy_counts == expected
    assert len(lazy_queries) == 4

    pg_db.expunge_all()

    # Select-in eager loading.
    with count_selects(pg_db) as selectin_queries:
        applications = pg_db.scalars(
            select(Application).options(selectinload(Application.interviews))
        ).all()

        selectin_counts = {app.id: len(app.interviews) for app in applications}

    assert selectin_counts == expected
    assert len(selectin_queries) == 2
