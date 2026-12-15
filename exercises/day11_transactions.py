from sqlalchemy import create_engine, select, delete, text, inspect
from sqlalchemy.orm import sessionmaker
from sqlalchemy.exc import IntegrityError, PendingRollbackError

import os
from app.models import Company
from uuid import uuid4
from dotenv import load_dotenv

load_dotenv(override=True)

engine = create_engine(
    os.getenv("TEST_DATABASE_URL"),
    pool_pre_ping=True,
    connect_args={"options": "-c timezone=Asia/Kolkata"},
)


SessionLocal = sessionmaker(
    bind=engine,
    autoflush=True,
    expire_on_commit=False,
)


data_company = {"name": "#Test1#"}
data_company1 = {"name": "#Test2#"}

with engine.connect() as conn:
    database_name = conn.scalar(text("SELECT current_database()"))
    print(database_name)
    if database_name != "careerflow_test":
        raise RuntimeError("Experiments require careerflow_test")

    # Exercise A
    with SessionLocal() as db1, SessionLocal() as db2:
        print("Exercise A")
        company = Company(**data_company)
        db1.add(company)
        db1.flush()
        stmt = select(Company)
        companies_db1 = db1.scalars(stmt).all()
        print([company.name for company in companies_db1])

        companies_db2 = db2.scalars(stmt).all()
        print([company.name for company in companies_db2])

        db1.commit()
        companies_db2 = db2.scalars(stmt).all()
        print([company.name for company in companies_db2])

        db1.execute(delete(Company).where(Company.name.in_(["#Test1#", "#Test2#"])))
        db1.commit()

        # Result
        # ['OpenAI']
        # []
        # ['OpenAI']

    # Exercise B
    with SessionLocal() as db1, SessionLocal() as db2:
        print("\nExercise B")
        company = Company(**data_company)
        company1 = Company(**data_company1)
        db1.add(company)
        db1.flush()
        stmt = select(Company)
        companies_db1 = db1.scalars(stmt).all()
        print([company.id for company in companies_db1])
        db1.rollback()
        companies_db2 = db2.scalars(stmt).all()
        print([company.id for company in companies_db2])

        db2.add(company1)
        db2.commit()
        stmt = select(Company)
        companies_db2 = db2.scalars(stmt).all()
        print([company.id for company in companies_db2])

        db1.execute(delete(Company).where(Company.name.in_(["#Test1#", "#Test2#"])))
        db1.commit()
        # Result
        # [15]
        # []
        # [16]
        # After flushing pk counter changes

    # Experiment C
    print("\nExercise C")

    # Successful transaction
    with SessionLocal.begin() as db:
        company = Company(name="Experiment_C_Success")
        db.add(company)
        db.flush()

        print("Inserted company ID:", company.id)

    # Automatically committed here

    with SessionLocal() as db:
        stmt = select(Company).where(Company.name == "Experiment_C_Success")
        company = db.scalars(stmt).one_or_none()

        print("Successful transaction persisted:", company is not None)

    # Failed transaction
    try:
        with SessionLocal.begin() as db:
            company = Company(name="Experiment_C_Failure")
            db.add(company)
            db.flush()

            print("Inserted company ID:", company.id)

            raise RuntimeError("Intentional transaction failure")

    except RuntimeError as e:
        print("Caught exception:", e)

    # Automatically rolled back

    with SessionLocal() as db:
        stmt = select(Company).where(Company.name == "Experiment_C_Failure")
        company = db.scalars(stmt).one_or_none()

        print("Failed transaction persisted:", company != None)

    # Cleanup
    with SessionLocal.begin() as db:
        db.execute(
            delete(Company).where(
                Company.name.in_(
                    [
                        "Experiment_C_Success",
                        "Experiment_C_Failure",
                    ]
                )
            )
        )

    # Experiment D
    print("\nExercise D")

    company_name = f"Experiment_D_{uuid4().hex[:8]}"

    with SessionLocal() as db:
        company = Company(name=company_name)

        db.add(company)
        db.flush()

        print("First company inserted:", company.id)

        try:
            duplicate = Company(name=company_name)

            db.add(duplicate)
            db.flush()

        except IntegrityError as e:
            print("Exception:", type(e).__name__)
            print("SQLSTATE:", e.orig.sqlstate)
            print("Constraint:", e.orig.diag.constraint_name)

        print("Session active:", db.is_active)
        print("In transaction:", db.in_transaction())

        # Attempt query before rollback
        try:
            db.scalars(select(Company)).all()

        except PendingRollbackError as e:
            print("Exception:", type(e).__name__)

        # Recover Session
        db.rollback()

        print("Session active after rollback:", db.is_active)
        print("In transaction after rollback:", db.in_transaction())

        stmt = select(Company).where(Company.name == company_name)

        result = db.scalars(stmt).all()

        print("Query successful after rollback")
        print("Remaining experiment companies:", len(result))

    # Experiment E
    print("\nExercise E")

    prefix = f"Experiment_E_{uuid4().hex[:8]}"

    name_a = f"{prefix}_A"
    name_b = f"{prefix}_B"
    name_c = f"{prefix}_C"

    experiment_names = [name_a, name_b, name_c]

    try:
        with SessionLocal.begin() as db:

            # Outer transaction
            company_a = Company(name=name_a)

            db.add(company_a)
            db.flush()

            print("Company A inserted")

            # Nested transaction
            try:
                with db.begin_nested():

                    company_b = Company(name=name_b)

                    db.add(company_b)
                    db.flush()

                    print("Company B inserted")

                    # Intentionally violate unique constraint
                    duplicate = Company(name=name_a)

                    db.add(duplicate)
                    db.flush()

            except IntegrityError as e:
                print("Nested transaction failed")
                print("SQLSTATE:", e.orig.sqlstate)

            # Outer transaction remains usable
            print("Session active:", db.is_active)

            company_c = Company(name=name_c)

            db.add(company_c)
            db.flush()

            print("Company C inserted")

        # Outer transaction committed automatically

        with SessionLocal() as db:
            stmt = (
                select(Company)
                .where(Company.name.in_(experiment_names))
                .order_by(Company.name)
            )

            companies = db.scalars(stmt).all()

            print("Persisted companies:")

            for company in companies:
                print(company.name)

    finally:
        # Remove only experiment records
        with SessionLocal.begin() as db:
            db.execute(delete(Company).where(Company.name.in_(experiment_names)))

    # Experiment F
    print("\nExercise F")

    # Part 1 — Autoflush enabled
    print("\nAutoflush enabled")

    name_a = f"Experiment_F_A_{uuid4().hex[:8]}"

    with SessionLocal() as db:
        company = Company(name=name_a)

        db.add(company)

        print("ID before SELECT:", company.id)
        print("Pending:", inspect(company).pending)

        stmt = select(Company).where(Company.name == name_a)

        result = db.scalars(stmt).all()

        print("ID after SELECT:", company.id)
        print("Persistent:", inspect(company).persistent)
        print("Matching records:", len(result))

        db.rollback()

    # Part 2 — Autoflush temporarily disabled
    print("\nAutoflush disabled")

    name_b = f"Experiment_F_B_{uuid4().hex[:8]}"

    with SessionLocal() as db:
        company = Company(name=name_b)

        db.add(company)

        print("ID before SELECT:", company.id)
        print("Pending:", inspect(company).pending)

        stmt = select(Company).where(Company.name == name_b)

        with db.no_autoflush:
            result = db.scalars(stmt).all()

            print("ID after SELECT:", company.id)
            print("Pending:", inspect(company).pending)
            print("Matching records:", len(result))

        # Explicit flush
        db.flush()

        result = db.scalars(stmt).all()

        print("ID after explicit flush:", company.id)
        print("Persistent:", inspect(company).persistent)
        print("Matching records after flush:", len(result))

        db.rollback()
