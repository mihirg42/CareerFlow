from datetime import date, datetime, timedelta
from unittest.mock import Mock

import pytest
from sqlalchemy import select

from app.models.company import Company

from app.models.user import User
from app.repositories.postgres_application_repository import PostgresApplicationRepository
from app.schemas.application import (
    ApplicationCreate, ApplicationListQuery, ApplicationStatus, ApplicationUpdate,
)


@pytest.fixture(params=["app_repository", "pg_app_repo"])
def listing(request, monkeypatch):
    repo = request.getfixturevalue(request.param)
    for company, title, day, salary in [
        ("Alpha", "Backend", 3, None),
        ("Beta_One", "Frontend", 1, 200),
        ("Alpha", "Data 100%", 3, 100),
        ("Gamma", "Back/end", 2, None),
        ("Alpha", "Data 1000", 4, 200),
    ]:
        repo.create(ApplicationCreate(
            company_name=company, job_title=title,
            applied_date=date(2025, 1, day), salary_expected=salary,
        ))
    # Make updates distinct even when the system clock repeats a microsecond.
    clock = Mock()
    start = repo.get_by_id(5)["created_at"]
    clock.now.side_effect = [start + timedelta(seconds=i) for i in (1, 2)]
    monkeypatch.setattr(f"{type(repo).__module__}.datetime", clock)
    repo.update_status(2, ApplicationStatus.SHORTLISTED)
    repo.update_status(1, ApplicationStatus.SHORTLISTED)
    monkeypatch.setattr(f"{type(repo).__module__}.datetime", datetime)
    return repo


def assert_listing(repo, expected, total=None, **params):
    items, count = repo.get_all(ApplicationListQuery(**params))
    assert count == (len(expected) if total is None else total)
    assert [item["id"] for item in items] == expected


@pytest.mark.parametrize("field, ascending, descending", [
    ("id", [1, 2, 3, 4, 5], [5, 4, 3, 2, 1]),
    ("created_at", [1, 2, 3, 4, 5], [5, 4, 3, 2, 1]),
    ("updated_at", [3, 4, 5, 2, 1], [1, 2, 5, 4, 3]),
    ("applied_date", [2, 4, 1, 3, 5], [5, 3, 1, 4, 2]),
    ("salary_expected", [3, 2, 5, 1, 4], [5, 2, 3, 4, 1]),
])
@pytest.mark.parametrize("order", ["asc", "desc"])
def test_sort(listing, field, ascending, descending, order):
    expected = ascending if order == "asc" else descending
    assert_listing(listing, expected, sort_by=field, sort_order=order)


@pytest.mark.parametrize("params, expected", [
    ({"status": "SHORTLISTED"}, [1, 2]),
    ({"company_id": 1}, [1, 3, 5]),
    ({"company_id": 99}, []),
    ({"applied_from": "2025-01-03"}, [1, 3, 5]),
    ({"applied_to": "2025-01-02"}, [2, 4]),
    ({"applied_from": "2025-01-03", "applied_to": "2025-01-03"}, [1, 3]),
    ({"company_id": 1, "status": "APPLIED", "search": "data",
      "applied_from": "2025-01-02", "applied_to": "2025-01-03"}, [3]),
    ({"search": "  ALpH  "}, [1, 3, 5]),
    ({"search": "eNd"}, [1, 2, 4]),
    ({"search": "%"}, [3]),
    ({"search": "_"}, [2]),
    ({"search": "/"}, [4]),
])
def test_filters(listing, params, expected):
    assert_listing(listing, expected, **params)


def test_filtered_page_across_tie(listing):
    params = dict(company_id=1, sort_by="applied_date", page_size=1)
    assert_listing(listing, [3], total=3, page=2, **params)
    assert_listing(listing, [], total=3, page=4, **params)


def test_company_reassignment(listing):
    new_id = None
    for name in ("New", "Alpha", "New"):
        listing.update(1, ApplicationUpdate(
            company_name=name, job_title="Backend", applied_date=date(2025, 1, 3),
            status=ApplicationStatus.SHORTLISTED,
        ))
        assert_listing(listing, [1, 3, 5] if name == "Alpha" else [3, 5], company_id=1)
        if new_id is None:
            # PostgreSQL consumes sequence values even on conflicting inserts.
            new_id = 4
            if isinstance(listing, PostgresApplicationRepository):
                new_id = listing.db.scalar(select(Company.id).where(Company.name == name))
        assert_listing(listing, [] if name == "Alpha" else [1], company_id=new_id)


def test_filtered_ownership(pg_db, pg_app_repo, pg_application_payload):
    user = User(email="second@example.com", password_hash="test", full_name="Other")
    pg_db.add(user)
    pg_db.flush()
    other = PostgresApplicationRepository(pg_db, user.id)
    for repo in (pg_app_repo, other, pg_app_repo):
        repo.create(pg_application_payload)
    pg_app_repo.create(pg_application_payload.model_copy(update={"job_title": "Sales"}))
    filters = dict(search="backend", company_id=1, status="APPLIED")
    assert_listing(pg_app_repo, [1, 3], **filters)
    assert_listing(pg_app_repo, [3], total=2, page_size=1, page=2, **filters)
    assert_listing(other, [2], **filters)
    assert_listing(other, [], search="Sales")
