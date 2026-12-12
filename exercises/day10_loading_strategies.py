from contextlib import contextmanager
from dataclasses import dataclass

from sqlalchemy import event, select
from sqlalchemy.exc import InvalidRequestError
from sqlalchemy.orm import (
    lazyload,
    joinedload,
    selectinload,
    raiseload,
)

from app.db.session import SessionLocal
from app.models import Application


@dataclass
class QueryStats:
    select_count: int = 0


@contextmanager
def count_selects(db):
    stats = QueryStats()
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
            stats.select_count += 1

    event.listen(
        connection,
        "before_cursor_execute",
        before_cursor_execute,
    )

    try:
        yield stats
    finally:
        event.remove(
            connection,
            "before_cursor_execute",
            before_cursor_execute,
        )


def print_result(
    name,
    stats,
    application_count,
    related_count,
):
    print(f"\n{name}")
    print("-" * 50)
    print(f"Applications retrieved: {application_count}")
    print(f"Related records retrieved: {related_count}")
    print(f"SELECT statements: {stats.select_count}")


def experiment_a():
    with SessionLocal() as db:
        with count_selects(db) as stats:
            stmt = (
                select(Application)
                .options(lazyload(Application.company))
                .order_by(Application.id)
            )

            applications = db.scalars(stmt).all()

            companies = set()

            for application in applications:
                company = application.company

                print(application.id, company.name)

                companies.add(company.id)

        print_result(
            "Experiment A - Lazy Loading",
            stats,
            len(applications),
            len(companies),
        )


def experiment_b():
    with SessionLocal() as db:
        with count_selects(db) as stats:
            stmt = (
                select(Application)
                .options(joinedload(Application.company))
                .order_by(Application.id)
            )

            applications = db.scalars(stmt).all()

            companies = set()

            for application in applications:
                company = application.company

                print(application.id, company.name)

                companies.add(company.id)

        print_result(
            "Experiment B - Joined Loading (Company)",
            stats,
            len(applications),
            len(companies),
        )


def experiment_c():
    with SessionLocal() as db:
        with count_selects(db) as stats:
            stmt = (
                select(Application)
                .options(selectinload(Application.interviews))
                .order_by(Application.id)
            )

            applications = db.scalars(stmt).all()

            interview_count = 0

            for application in applications:
                interviews = application.interviews

                interview_count += len(interviews)

                print(
                    application.id,
                    len(interviews),
                )

        print_result(
            "Experiment C - Select-in Loading (Interviews)",
            stats,
            len(applications),
            interview_count,
        )


def experiment_d():
    with SessionLocal() as db:
        with count_selects(db) as stats:
            stmt = (
                select(Application)
                .options(joinedload(Application.interviews))
                .order_by(Application.id)
            )

            applications = db.scalars(stmt).unique().all()

            interview_count = 0

            for application in applications:
                interviews = application.interviews

                interview_count += len(interviews)

                print(
                    application.id,
                    len(interviews),
                )

        print_result(
            "Experiment D - Joined Loading (Interviews)",
            stats,
            len(applications),
            interview_count,
        )


def experiment_e():
    with SessionLocal() as db:
        with count_selects(db) as stats:
            stmt = (
                select(Application)
                .options(raiseload(Application.company))
                .order_by(Application.id)
                .limit(1)
            )

            application = db.scalars(stmt).first()

            print("\nExperiment E - Raise Loading")
            print("-" * 50)

            if application is None:
                print("No applications found. Seed data required.")
                return

            try:
                print(application.company.name)

            except InvalidRequestError as exc:
                print(f"Expected exception: {exc}")

            else:
                raise AssertionError("Expected raiseload to prevent lazy loading")

        print_result(
            "Experiment E - Result",
            stats,
            1,
            0,
        )


def main():
    experiment_a()
    experiment_b()
    experiment_c()
    experiment_d()
    experiment_e()


if __name__ == "__main__":
    main()
