from app.schemas.application import ApplicationListQuery
import pytest

from app.schemas.application import (
    ApplicationCreate,
    ApplicationUpdate,
    ApplicationStatus,
)

from app.exceptions import ApplicationNotFoundError
from app.repositories.application_repository import InMemoryApplicationRepository


def test_repository_isolation(application_data):
    repo1 = InMemoryApplicationRepository()
    repo2 = InMemoryApplicationRepository()

    repo1.create(ApplicationCreate(**application_data))

    assert len(repo1.get_all(ApplicationListQuery())[0]) == 1
    assert repo2.get_all(ApplicationListQuery()) == ([], 0)


def test_create_returns_copy(app_repository, application_data):
    result = app_repository.create(ApplicationCreate(**application_data))

    result["company_name"] = "Modified Company"

    saved = app_repository.get_by_id(result["id"])

    assert saved["company_name"] == "Microsoft"


def test_get_by_id_returns_copy(app_repository, application_data):
    result = app_repository.create(ApplicationCreate(**application_data))

    app_id = result["id"]

    retrieved = app_repository.get_by_id(app_id)
    retrieved["company_name"] = "Modified Company"

    assert app_repository.get_by_id(app_id)["company_name"] == "Microsoft"


def test_get_all_returns_copies(app_repository, application_data):
    result = app_repository.create(ApplicationCreate(**application_data))

    applications, total = app_repository.get_all(ApplicationListQuery())
    assert total == 1

    applications[0]["company_name"] = "Modified Company"
    applications.clear()

    saved = app_repository.get_by_id(result["id"])

    assert saved["company_name"] == "Microsoft"
    assert len(app_repository.get_all(ApplicationListQuery())[0]) == 1


def test_update_returns_copy(app_repository, application_data):
    result = app_repository.create(ApplicationCreate(**application_data))

    app_id = result["id"]

    update = ApplicationUpdate(
        **{
            **application_data,
            "company_name": "Google",
            "status": ApplicationStatus.APPLIED,
        }
    )

    updated = app_repository.update(app_id, update)

    assert updated["company_name"] == "Google"

    updated["company_name"] = "Modified Company"

    assert app_repository.get_by_id(app_id)["company_name"] == "Google"


def test_update_status_returns_copy(app_repository, application_data):
    result = app_repository.create(ApplicationCreate(**application_data))

    app_id = result["id"]

    updated = app_repository.update_status(app_id, ApplicationStatus.SHORTLISTED)

    assert updated["status"] == ApplicationStatus.SHORTLISTED

    updated["status"] = ApplicationStatus.REJECTED

    assert app_repository.get_by_id(app_id)["status"] == ApplicationStatus.SHORTLISTED


def test_repository_get_missing(app_repository):
    with pytest.raises(ApplicationNotFoundError):
        app_repository.get_by_id(999)


def test_repository_update_missing(app_repository, application_data):
    update = ApplicationUpdate(**application_data, status=ApplicationStatus.APPLIED)

    with pytest.raises(ApplicationNotFoundError):
        app_repository.update(999, update)


def test_repository_delete_missing(app_repository):
    with pytest.raises(ApplicationNotFoundError):
        app_repository.delete(999)


def test_repository_patch_missing(app_repository):
    with pytest.raises(ApplicationNotFoundError):
        app_repository.update_status(999, ApplicationStatus.SHORTLISTED)
